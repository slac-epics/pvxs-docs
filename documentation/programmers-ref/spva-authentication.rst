.. _authn_and_authz:

|security| Authentication
==========================

:ref:`Authentication and Authorization<glossary_auth_vs_authz>` with Secure PVAccess.
**Authentication** (AuthN) determines and verifies identity; **Authorization** (AuthZ) enforces access rights to PV resources.

Secure PVAccess enhances EPICS access security with fine-grained control based on:

- Authentication Mode
- Authentication Method
- Certifying Authority
- Protocol

.. _authentication_modes:

Authentication Modes
------------------------

- ``Mutual`` (mutual TLS): Both client and server present X.509 certificates and
  authenticate each other during the TLS 1.3 handshake. The connection is fully
  encrypted and both identities are cryptographically verified. In SPVA access control,
  ``METHOD`` is ``x509``. This is the recommended mode for all production deployments.
- ``Server-only`` (TLS with anonymous client): Only the server presents a certificate;
  the client verifies the server but sends no client certificate. The channel is
  encrypted but only the server identity is authenticated. In SPVA, ``METHOD`` is
  ``ca`` or ``anonymous`` with ``PROTOCOL`` set to ``tls``.
- ``Un-authenticated`` (legacy channel): The client names its user and host in its
  connection validation reply, over a plain TCP connection. In SPVA, ``METHOD`` is
  ``ca``. Backward-compatible with Classic Channel Access / legacy PVA clients.
- ``Unknown`` (anonymous legacy): No credentials and no TLS. In SPVA, ``METHOD``
  is ``anonymous``.

.. _determining_identity:

Legacy Authentication Mode
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Methods:

- ``anonymous`` - ``Unknown``
- ``ca`` - ``Un-authenticated``

.. image:: pvaident.png
   :alt: Identity in PVAccess
   :align: center

1. The client's connection validation reply names the method. For ``ca`` it also carries
   the client's ``user`` and ``host`` names, for example ``george`` and ``host.example.org``.
2. The server records them: pvxs in ``ClientCredentials`` (:ref:`peer_credentials`),
   pvAccessCPP in ``PeerInfo`` (:ref:`peer_info`).
3. pvxs passes them to ``asAddClientIdentity()``, with ``METHOD`` ``ca`` or ``anonymous``,
   ``PROTOCOL`` ``tcp``, and the client's network address as the host. pvAccessCPP passes
   them to ``asAddClient()`` ...
4. for authorization through the ``ACF`` definitions of ``UAG`` and ``ASG`` ...
5. to control access to PVs

Secure PVAccess Authentication Mode
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Methods:

- server: ``x509`` / client: ``x509`` - ``Mutual``
- server: ``x509`` - ``Server-Only``

.. image:: spvaident.png
   :alt: Identity in Secure PVAccess
   :align: center

1. Client identity optionally established via X.509 certificate during TLS handshake:

.. code-block:: shell

    CN: greg
    O: SLAC.stanford.edu
    OU: SLAC National Accelerator Laboratory
    C: US

2. EPICS agent optionally verifies certificate via trust chain

3. PeerCredentials structure provides peer information:

- :ref:`peer_credentials`

4. Extended ``asAddClientIdentity()`` function provides

- :ref:`identity_structure`

5. Secure authorization control enhanced with:

- ``METHOD``
- ``AUTHORITY``
- ``PROTOCOL``

through the ACF definitions of ASGs ...

6. to control access to PVs

What a programmer receives from the connection layer
-----------------------------------------------------

When a peer connects, pvxs records its identity in a
:doc:`pvxs::server::ClientCredentials </maintainer-docs/api-reference-pvxs-server-clientcredentials>`.
Every operation carries it, as ``credentials()``. The fields present depend on the
authentication mode:

.. code-block:: c++

   #include <iostream>

   #include <pvxs/nt.h>
   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>

   int main() {
       using namespace pvxs;

       auto pv(server::SharedPV::buildMailbox());
       pv.onPut([](server::SharedPV& pv, std::unique_ptr<server::ExecOp>&& op, Value&& value) {
           const auto& cred = op->credentials();
           // cred->method    : "anonymous", "ca" or "x509"
           // cred->account   : the user name the client sent, or the certificate's CN for x509
           // cred->authority : for x509, the CN of each certificate authority in the chain, root first, one per line
           // cred->subject   : for x509, the certificate subject as key and value pairs
           // cred->peer      : the client's address
           // cred->isTLS     : true when the connection uses TLS
           // cred->roles()   : the account's groups on this host
           std::cout << cred->method << " " << cred->account << " from " << cred->peer << "\n";
           pv.post(value);
           op->reply();
       });
       pv.open(nt::NTScalar{TypeCode::Float64}.create());

       auto serv(server::Server::fromEnv());
       serv.addPV("MY:PV", pv);
       serv.run();
   }

In mutual TLS, ``cred->method`` is ``"x509"``, ``cred->account`` is the CN from the
peer's certificate, and ``cred->isTLS`` is ``true``. In server-only TLS, ``cred->isTLS``
is ``true`` and ``cred->method`` is ``"ca"`` or ``"anonymous"``. Over plain TCP,
``cred->isTLS`` is ``false``.

The ``authority`` field (see :ref:`peer_credentials`) is what ``AUTHORITY`` ACF rules
match.

Configuring the authentication mode
-------------------------------------

The keychain files present at startup decide the mode:

- **Mutual TLS**: both the server and the client have a keychain holding a certificate.
  A server asks every TLS client for a certificate and verifies any it is given.
- **Server-only TLS**: the server has a keychain holding a certificate, and the client's
  keychain holds only a trust anchor (obtained with
  ``authnstd --trust-anchor --issuer <Issuer SKID>``).
- **Plain TCP**: the client has no keychain, or the server has none.

A server accepts TLS clients that present no certificate, unless ``EPICS_PVAS_TLS_OPTIONS``
contains ``client_cert=require``:

.. code-block:: shell

   ## TLS server that also accepts clients without a certificate
   export EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12

   ## TLS server that refuses TLS clients without a certificate
   export EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12
   export EPICS_PVAS_TLS_OPTIONS="client_cert=require"

.. _site_authenticators:

Site Authenticators
--------------------

Authenticators generate certificates and place them in the PKCS#12 keychain file using credentials (tickets, tokens, or other identity-affirming data) from existing authentication methods. Command-line tools prefixed with ``authn`` (e.g., ``authnstd``) are the interfaces to these authenticators.

Reference Authenticators
^^^^^^^^^^^^^^^^^^^^^^^^^

.. _pvacms_type_0_auth_methods:

TYPE ``0`` - Basic Credentials
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Uses basic information:

  - CN: Common name

    - Commandline flag: ``-n`` ``--name``
    - Username

  - O: Organisation

    - Commandline flag: ``-o`` ``--organization``
    - Hostname
    - IP address

  - OU: Organisational Unit

    - Commandline flag: ``--ou``, which may be given more than once
    - Supplied innermost first: see :ref:`naming a unit inside another unit <nested_organizational_units>`

  - C: Country

    - Commandline flag: ``-c`` ``--country``
    - Default ``US``

- No verification performed
- Certificates start in ``PENDING_APPROVAL`` and need an administrator's approval, unless
  PVACMS does not require approval for their usage (see :ref:`pvacms_configuration`) or they
  inherit an earlier approval (see :ref:`prior-approval inheritance <authnstd_prior_approval>`)

.. _pvacms_type_1_auth_methods:

TYPE ``1`` - Independently Verifiable Tokens
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Tokens verified independently or via endpoint
- Verification methods:

  - Token signature verification
  - Token payload validation
  - Verification endpoint calls

.. _pvacms_type_2_auth_methods:

TYPE ``2`` - Source Verifiable Tokens
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Requires programmatic API integration (e.g., Kerberos)
- Adds verifiable data to :ref:`certificate_creation_request_CCR` message
- :ref:`pvacms` uses method-specific libraries for verification


Environment variables for authenticators
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``authnstd`` reads all of the following variables. ``authnldap`` reads all but the
organizational unit and country. ``authnkrb`` takes the subject from the Kerberos ticket, so it
ignores the name, organization, organizational unit and country.

For the name, organization, organizational unit and country, a server certificate takes the
``EPICS_PVAS_AUTH_*`` value when it is set and the ``EPICS_PVA_AUTH_*`` value otherwise; client
and IOC certificates take the ``EPICS_PVA_AUTH_*`` value. For the issuer and the status request,
every certificate takes the ``EPICS_PVA_AUTH_*`` value when it is set and the
``EPICS_PVAS_AUTH_*`` value otherwise.

.. list-table::
   :widths: 30 22 48
   :header-rows: 1

   * - Variable
     - Value
     - Meaning
   * - ``EPICS_PVA_AUTH_CERT_VALIDITY_MINS``
     - A duration, for example ``30``, ``1d`` or ``1y6M``
     - Requested certificate validity; see :ref:`duration_strings`. A plain number means
       minutes. When it is unset, PVACMS applies its default.
   * - ``EPICS_PVA_AUTH_NAME``, ``EPICS_PVAS_AUTH_NAME``
     - For example ``archiver``, ``IOC1``, ``greg``
     - Common name (CN). Default: the logged-in user name.
   * - ``EPICS_PVA_AUTH_ORGANIZATION``, ``EPICS_PVAS_AUTH_ORGANIZATION``
     - For example ``SLAC.STANFORD.EDU``, ``KLYS:LI01:101``
     - Organization (O). Default: the host name.
   * - ``EPICS_PVA_AUTH_ORGANIZATIONAL_UNIT``, ``EPICS_PVAS_AUTH_ORGANIZATIONAL_UNIT``
     - For example ``ops``, ``staff;beamline``
     - Organizational units (OU), separated by ``;`` and read innermost first, so
       ``staff;beamline`` means staff sits inside beamline. See
       :ref:`naming a unit inside another unit <nested_organizational_units>`. Default: none.
   * - ``EPICS_PVA_AUTH_COUNTRY``, ``EPICS_PVAS_AUTH_COUNTRY``
     - For example ``US``, ``CA``
     - Country (C): a two-letter country code. Default ``US``.
   * - ``EPICS_PVA_AUTH_ISSUER``, ``EPICS_PVAS_AUTH_ISSUER``
     - Issuer SKIDs, separated by spaces or commas
     - The certificate authorities to use; the first one issues the certificate. Write each
       as the ``Issuer SKID`` that PVACMS prints at start-up: at least eight hexadecimal
       digits, and all 40 for an authority the keychain does not already hold. A first
       request needs it, unless the keychain already holds the authority. ``--issuer``
       replaces it.
   * - ``EPICS_PVA_AUTH_NO_STATUS``, ``EPICS_PVAS_AUTH_NO_STATUS``
     - ``YES``
     - Ask for a certificate without status monitoring, as ``--no-status`` does. PVACMS can
       be configured to ignore the request.
   * - ``EPICS_PVA_CERT_PV_PREFIX``
     - A prefix, default ``CERT``
     - The prefix of the PVACMS PVs to contact, for every certificate usage.
       ``--cert-pv-prefix`` replaces it.

A client certificate goes to the keychain that ``EPICS_PVA_TLS_KEYCHAIN`` names. A server or
IOC certificate goes to the one that ``EPICS_PVAS_TLS_KEYCHAIN`` names, or
``EPICS_PVA_TLS_KEYCHAIN`` when that is unset. Either may end with ``;`` and the keychain
password. The defaults are ``client.p12`` and ``server.p12`` in ``${XDG_CONFIG_HOME}/pva/1.5/``.

Included Reference Authenticators
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

pvxs-cms provides three reference authenticator implementations:

- ``authnstd`` : Standard Authenticator - unverified credentials, TYPE ``0``
- ``authnkrb`` : Kerberos Authenticator - a Kerberos ticket, which PVACMS checks, TYPE ``2``
- ``authnldap``: LDAP Authenticator - LDAP directory login for identity verification, TYPE ``2``

``authnkrb`` and ``authnldap``, and their checks in PVACMS, are built only when
``PVXS_ENABLE_KRB_AUTH`` or ``PVXS_ENABLE_LDAP_AUTH`` is ``YES`` in the pvxs-cms build
configuration, for example in ``CONFIG_SITE.local``.

``authnstd`` configuration and usage
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``authnstd`` is a TYPE ``0`` authenticator using explicitly specified, unverified credentials.

- ``CN``: logged-in username, overridden by ``-n``/``--name`` or ``EPICS_PVA_AUTH_NAME``/``EPICS_PVAS_AUTH_NAME``
- ``O``: hostname or IP address, overridden by ``-o``/``--organization`` or ``EPICS_PVA_AUTH_ORGANIZATION``/``EPICS_PVAS_AUTH_ORGANIZATION``
- ``OU``: not set by default, overridden by ``--ou`` or ``EPICS_PVA_AUTH_ORGANIZATIONAL_UNIT``/``EPICS_PVAS_AUTH_ORGANIZATIONAL_UNIT``.
  A certificate may name more than one, innermost first: see :ref:`naming a unit inside another unit <nested_organizational_units>`
- ``C``: ``US``, overridden by ``-c``/``--country`` or ``EPICS_PVA_AUTH_COUNTRY``/``EPICS_PVAS_AUTH_COUNTRY``

.. _authnstd_prior_approval:

**Prior-approval inheritance**

Because ``authnstd`` carries no cryptographic identity proof, PVACMS cannot verify the
caller's identity independently. When PVACMS requires administrator approval for the
certificate's usage, a new certificate from ``authnstd`` starts in ``PENDING_APPROVAL``.

PVACMS skips that step when the most recently updated certificate with exactly the same subject
(CN, O, the organizational units in order, and C) is approved: the new certificate starts
``VALID``. A certificate counts as approved when an administrator approved it, when it inherited
an approval this way, or when PVACMS did not require approval for it. Revoking or denying a
certificate withdraws its approval, so the next request waits for an administrator again. The
public key plays no part in the match.

This means:

- First request for a new subject: ``PENDING_APPROVAL``, and an administrator approves it once
- A later request for the same subject, once the earlier certificate has expired: ``VALID``,
  inheriting the earlier approval

While a certificate for the subject is ``PENDING``, ``PENDING_APPROVAL``, ``VALID`` or
``PENDING_RENEWAL``, PVACMS refuses another ``authnstd`` request for that subject with
``Duplicate Certificate Subject``, unless the request renews that certificate (see
:ref:`cert_management`).

**usage**

.. code-block:: text

    authnstd - Secure PVAccess Standard Authenticator

    Generates client, server, or ioc certificates based on the Standard Authenticator. 
    Uses specified parameters to create certificates that require administrator APPROVAL before becoming VALID.

    usage:
      authnstd [options]                          Create certificate in PENDING_APPROVAL state
      authnstd (-h | --help)                      Show this help message and exit
      authnstd (-V | --version)                   Print version and exit

    options:
      (-u | --cert-usage) <usage>                Specify the certificate usage.  client|server|ioc.  Default `client`
      (-n | --name) <name>                       Specify common name of the certificate. Default <logged-in-username>
      (-o | --organization) <organization>       Specify organisation name for the certificate. Default <hostname>
            --ou <org-unit>                      Specify organisational unit for the certificate. Default <blank>
                                                 May be given more than once to name a nested unit.  Give the innermost
                                                 unit first: `--ou staff --ou beamline` means staff is inside beamline
      (-c | --country) <country>                 Specify country for the certificate. Default locale setting if detectable otherwise `US`
      (-t | --time) <minutes>                    Duration of the certificate in minutes.  e.g. 30 or 1d or 1y3M2d4m
                                                 Default set by PVACMS for the usage
      (-D | --daemon)                            Start a daemon that re-requests a certificate on expiration`
            --cert-pv-prefix <cert_pv_prefix>    Specifies the pv prefix to use to contact PVACMS.  Default `CERT`
            --add-config-uri                     Add a config uri to the generated certificate
            --force                              Force overwrite if certificate exists
      (-a | --trust-anchor)                      Download Trust Anchors into keychain file.  Do not create a certificate
                                                 Replaces the trust anchors the keychain holds with the issuers named
      (-s | --no-status)                         Request that status checking not be required for this certificate
      (-i | --issuer) <issuer_ids>               The issuer IDs of the PVACMS services to contact, given once as one list
                                                 separated by whitespace or by a comma.  All four of these name the same two:
                                                   --issuer "aaaa bbbb"      --issuer aaaa,bbbb
                                                   EPICS_PVA_AUTH_ISSUER="aaaa bbbb"    EPICS_PVA_AUTH_ISSUER=aaaa,bbbb
                                                 The first issuer named is asked to mint.  --issuer adds an authority to the
                                                 keychain's trust anchors and never removes one; --trust-anchor replaces the
                                                 whole set with the list named.  Naming more than one issuer only means
                                                 something when trust is being established, which is --trust-anchor or a
                                                 keychain that holds no trust anchor yet
                                                 If not specified (default) broadcast to any that are listening
      (-v | --verbose)                           Verbose mode
      (-d | --debug)                             Debug mode

The ``-t`` / ``--time`` value accepts :ref:`duration_strings`. The country defaults to ``US``.
Without ``--force``, ``authnstd`` leaves a keychain that holds an unexpired certificate as it
is. ``-D`` adds the configuration URI to the certificate and renews it (see
:ref:`cert_management`); ``--add-config-uri`` adds the configuration URI without staying
running.

A request goes to the first issuer named. With no issuer named, it goes to any PVACMS that
answers, and only when the keychain already holds the certificate authority: otherwise
``authnstd`` refuses before sending anything. ``--trust-anchor`` with no issuer named exits
with status 14. When the new certificate waits for approval, ``authnstd`` prints a certificate
request identifier to send to the administrator (see :ref:`authnstd_tool`).

``authnstd`` exits with status 0 on success and 255 when the request fails, as it does when no
issuer is named. It exits with 10 for ``-V`` combined with another option, 13 for an unknown
``-u`` value, 14 when ``--trust-anchor`` names no issuer or does not complete, 15 for a repeated
``--ou`` value or one containing ``;``, and 16 when ``--issuer`` is given twice or its value is
not a list of issuer identifiers.

**Examples**

The examples assume that ``EPICS_PVA_AUTH_ISSUER`` names the certificate authority, or that the
keychain already holds it:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=<Issuer SKID from the PVACMS banner>

.. code-block:: shell

    # create a client certificate for greg@slac.stanford.edu
    authnstd -u client -n greg -o slac.stanford.edu

.. code-block:: shell

    # create a server certificate for IOC1
    authnstd -u server -n IOC1 -o "KLI:LI01:10" --ou "FACET"

.. code-block:: shell

    # create a client certificate for current user with no status monitoring
    authnstd --no-status


.. code-block:: shell

    # create an IOC certificate for gateway1
    authnstd -u ioc -n gateway1 -o bridge.ornl.gov --ou "Networking"


.. code-block:: shell

    # create a client certificate for someone in the staff group of the beamline:
    # innermost unit first, so this says staff sits inside beamline
    authnstd -u client -n visitor -o lbnl --ou staff --ou beamline


.. code-block:: shell

    # Download the Trust Anchor into your keychain file for server-only authenticated connections.
    # This always needs an issuer named, here by EPICS_PVA_AUTH_ISSUER.
    authnstd --trust-anchor

.. _nested_organizational_units:

**Naming a unit inside another unit**

A certificate may name more than one organisational unit, and the order says which unit
encloses which.  Values are supplied **innermost first**, so
``--ou staff --ou beamline`` produces the subject
``CN=visitor,OU=staff,OU=beamline,O=lbnl,C=US``, which reads left to right as: the holder is in
staff, staff is in beamline, beamline is in lbnl.  Every unit is an ancestor of the common name.

Getting the order backwards does not fail.  It produces a certificate asserting the opposite
containment, which every access rule written against it will then read the other way round, so
it is worth checking.

This matters because an access rule may name a unit rather than a person.  A rule naming the
beamline admits anyone whose certificate places them at or below the beamline, so somebody
joining the staff group needs a certificate saying so and no rule has to be edited.

A rule entry places a condition only on the fields it names, and its units must appear among the
holder's units in the same relative order, though not necessarily next to one another.  So an
entry naming one unit is a test for that unit anywhere in the path: ``OU=beamline`` admits both
``OU=beamline`` and ``OU=staff,OU=beamline``.  Position starts to matter once the entry names
more than one unit: ``OU=staff,OU=beamline`` admits a holder whose units are
``OU=staff,OU=beamline`` and refuses one whose units are ``OU=beamline,OU=staff``, because that
claims a beamline inside a staff group.

Note that this is not the same question the certificate manager asks when it decides whether two
subjects are the same holder, which is described below.

Three consequences worth stating plainly:

- **A value cannot repeat.**  ``--ou beamline --ou beamline`` would say the beamline sits inside
  itself, which nothing can satisfy, so it is refused.
- **Two sibling units are two certificates, not one certificate with two units.**  Somebody who
  belongs to both the beamline and the workshop holds one certificate for each.  A single
  subject naming both would be read as one enclosing the other.
- **Order is part of who you are.**  A certificate for ``OU=staff,OU=beamline`` and one for
  ``OU=beamline,OU=staff`` are different holders and both may exist.  So are
  ``OU=beamline`` and ``OU=staff,OU=beamline``: a shorter path is a different holder, not the
  same one described less fully.

Through the environment the values share one variable and are separated by ``;``, again
innermost first:

.. code-block:: shell

    export EPICS_PVA_AUTH_ORGANIZATIONAL_UNIT="staff;beamline"

A unit name containing a ``;`` cannot be expressed that way, and ``--ou`` refuses it too.


**Setup of standard authenticator in Docker Container for testing**

Source: ``example/docker/spva_std`` in pvxs-cms

- users (unix), each with password "secret"

  - ``pvacms`` - service
  - ``admin`` - includes a configured PVACMS administrator certificate
  - ``softioc``
  - ``client``

- services

  - PVACMS


``authnkrb`` configuration and usage
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``authnkrb`` is a TYPE ``2`` authenticator. It takes the subject from the Kerberos ticket that
``kinit`` obtains:

.. code-block:: shell

    kinit -l 24h greg@SLAC.STANFORD.EDU

- ``CN``: the principal name, before the ``@``
- ``O``: the realm, after the ``@``
- ``OU``: not set
- ``C``: not set

PVACMS checks the ticket, so the certificate starts ``VALID`` without administrator approval.
Its renewal deadline (``renew_by``) is the end of the ticket, or its expiry if that comes
first: renew it with a fresh ticket before then (see :ref:`cert_management`). Its validity is
what ``-t`` asks for, or the PVACMS default.

**usage**

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Option
     - Meaning
   * - ``-u``, ``--cert-usage`` ``<usage>``
     - ``client`` (default), ``server`` or ``ioc``
   * - ``-t``, ``--time`` ``<duration>``
     - Requested validity; see :ref:`duration_strings`
   * - ``--krb-validator`` ``<service-name>``
     - The PVACMS service name, default ``pvacms``. The service principal is
       ``<service-name>/cluster@<realm>``.
   * - ``--krb-realm`` ``<realm>``
     - The realm of the service principal. Default: the realm of the ticket.
   * - ``-i``, ``--issuer`` ``<issuer_id>``
     - The certificate authority to ask: one Issuer SKID
   * - ``--cert-pv-prefix`` ``<prefix>``
     - The PVACMS PV prefix. Default ``CERT``.
   * - ``-s``, ``--no-status``
     - Ask for a certificate without status monitoring
   * - ``-D``, ``--daemon``
     - Keep running and renew the certificate (see :ref:`cert_management`)
   * - ``--force``
     - Request a certificate even when the keychain holds an unexpired one
   * - ``-v``, ``--verbose``; ``-d``, ``--debug``
     - More output
   * - ``-V``, ``--version``; ``-h``, ``--help``
     - Print the version, or the help, and exit

A PVACMS built with the Kerberos authenticator also accepts ``--krb-keytab <keytab file>``,
``--krb-realm <realm>`` (default ``EPICS.ORG``) and ``--krb-validator <validator-service>``
(default ``pvacms``), which set the same values as the following variables.

**Environment Variables for PVACMS AuthnKRB Verifier**

.. list-table::
   :widths: 30 20 50
   :header-rows: 1

   * - Variable
     - Option
     - Meaning
   * - ``KRB5_KTNAME``, ``KRB5_CLIENT_KTNAME``
     - ``pvacms --krb-keytab``
     - PVACMS only. The keytab holding the PVACMS service key, which PVACMS uses to check
       tickets. PVACMS refuses Kerberos requests until a keytab is named.
   * - ``EPICS_AUTH_KRB_VALIDATOR_SERVICE``
     - ``--krb-validator``
     - The service name, default ``pvacms``. The service principal is
       ``<service>/cluster@<realm>``.
   * - ``EPICS_AUTH_KRB_REALM``
     - ``--krb-realm``
     - The realm of the service principal. PVACMS defaults to ``EPICS.ORG``, and
       ``authnkrb`` to the realm of the ticket.

**Setup of Kerberos in Docker Container for testing**

Source: ``example/docker/spva_krb`` in pvxs-cms

- users (both unix and kerberos principals)

  - ``pvacms`` - runs PVACMS; the service principal ``pvacms/cluster@EPICS.ORG`` has its keytab in ``~/.config/krb5/pvacms.keytab``
  - ``admin`` - principal with password "secret" (includes a configured PVACMS administrator certificate)
  - ``softioc`` - service principal with password "secret"
  - ``client`` - principal with password "secret"

- services

  - KDC
  - kadmin Daemon
  - PVACMS


``authnldap`` configuration and usage
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``authnldap`` is a TYPE ``2`` authenticator. It signs in to the Lightweight Directory Access
Protocol (LDAP) directory as the user, stores the request's public key in the user's
``epicsPublicKey`` attribute, and signs the request with the private key. PVACMS reads the key
back from the directory and checks the signature, so the certificate starts ``VALID`` without
administrator approval.

- ``CN``: LDAP username, the ``uid`` in ``uid=<name>,ou=People,dc=...``
- ``O``: the organization: ``-o``, else ``EPICS_PVA_AUTH_ORGANIZATION``
  (``EPICS_PVAS_AUTH_ORGANIZATION`` for a server certificate), else the host name.
  ``authnldap`` signs in as ``uid=<name>,ou=People,dc=<each dot-separated part>``, so the
  organization must be the directory's domain, for example ``epics.org`` for
  ``dc=epics,dc=org``.
- ``OU``: not set
- ``C``: not set


**usage**

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Option
     - Meaning
   * - ``-u``, ``--cert-usage`` ``<usage>``
     - ``client`` (default), ``server`` or ``ioc``
   * - ``-n``, ``--name`` ``<name>``
     - The LDAP user name, and the certificate's CN. Default: the logged-in user name.
   * - ``-o``, ``--organization`` ``<organization>``
     - The domain, for example ``epics.org`` for ``dc=epics,dc=org``, and the certificate's O.
       Default: the host name.
   * - ``-p``, ``--password`` ``<password>``
     - The LDAP password. Without it, ``authnldap`` prompts for it.
   * - ``--ldap-host`` ``<hostname>``
     - The LDAP server. Default ``localhost``.
   * - ``--ldap-port`` ``<port>``
     - The LDAP server port. Default ``389``.
   * - ``-t``, ``--time`` ``<duration>``
     - Requested validity; see :ref:`duration_strings`
   * - ``-i``, ``--issuer`` ``<issuer_id>``
     - The certificate authority to ask: one Issuer SKID
   * - ``--cert-pv-prefix`` ``<prefix>``
     - The PVACMS PV prefix. Default ``CERT``.
   * - ``-s``, ``--no-status``
     - Ask for a certificate without status monitoring
   * - ``-D``, ``--daemon``
     - Keep running and renew the certificate (see :ref:`cert_management`)
   * - ``--force``
     - Request a certificate even when the keychain holds an unexpired one
   * - ``-v``, ``--verbose``; ``-d``, ``--debug``
     - More output
   * - ``-V``, ``--version``; ``-h``, ``--help``
     - Print the version, or the help, and exit

A PVACMS built with the LDAP authenticator also accepts ``--ldap-host <host>`` (default
``localhost``) and ``--ldap-port <port>`` (default ``389``), which set the same values as the
following variables.

**Environment Variables for authnldap and PVACMS AuthnLDAP Verifier**

.. list-table::
   :widths: 30 20 50
   :header-rows: 1

   * - Variable
     - Option
     - Meaning
   * - ``EPICS_AUTH_LDAP_HOST``
     - ``--ldap-host``
     - Trusted hostname of the LDAP server. Default ``localhost``.
   * - ``EPICS_AUTH_LDAP_PORT``
     - ``--ldap-port``
     - LDAP server port number. Default ``389``.

**Setup of LDAP in Docker Container for testing**

Source: ``example/docker/spva_ldap`` in pvxs-cms

- users (both unix and LDAP users)

  - ``pvacms`` - service with verifier for LDAP service
  - ``admin`` - principal with password "secret" (includes a configured PVACMS administrator certificate)
  - ``softioc`` - service principal with password "secret"
  - ``client`` - principal with password "secret"

- services

  - LDAP service + example schemas
  - PVACMS
