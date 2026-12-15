.. _programmers_tools:

Tools and Development Setup
============================

This page lists the executables that pvxs, pvxs-cms, and p4p provide, and
walks through standing up a working Secure PVAccess environment from
scratch.  Read this before the cookbook sections: many of them reference
these tools by name without re-explaining what they are.

Tools provided
--------------

**From pvxs** (built in step 2 of :doc:`building`):

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Tool
     - Purpose
   * - ``pvxget``
     - One-shot GET of one or more PVs
   * - ``pvxput``
     - One-shot PUT to a PV
   * - ``pvxmonitor``
     - Subscribe and print updates until interrupted
   * - ``pvxinfo``
     - Print the type structure of a PV
   * - ``pvxcall``
     - PVAccess RPC call
   * - ``pvxlist``
     - Discover servers and list PVs
   * - ``pvxvct``
     - Virtual cable tester: shows the PVAccess search and beacon traffic
       that reaches a host
   * - ``pvxmshim``
     - Forwards PVAccess search and beacon packets to and from an IPv4
       multicast group, for clients and servers that do not support
       multicast
   * - ``softIocPVX``
     - Soft IOC using the pvxs server

**From pvxs-cms** (built in step 3 of :doc:`building`).  ``pvacms`` and
the authenticators are built when ``PVXS_ENABLE_PVACMS`` is ``YES``, the
default for host builds; ``authnkrb`` and ``authnldap`` also need
``PVXS_ENABLE_KRB_AUTH = YES`` and ``PVXS_ENABLE_LDAP_AUTH = YES``:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Tool
     - Purpose
   * - ``pvacms``
     - **Certificate Management Service**: the server process that acts
       as a certificate authority for your EPICS network.  It issues,
       approves, revokes, and monitors the status of certificates.  See
       :doc:`/user-manual/pvacms` for full configuration reference.
   * - ``pvxcert``
     - **Certificate management client**: list the certificates that
       exist, query the live status of one, approve or deny pending
       requests, and revoke active ones.  See :doc:`/user-manual/cli`
       for the full option set.
   * - ``authnstd``
     - **Standard authenticator**: requests a certificate from PVACMS
       using self-declared credentials (username and hostname).
       Certificates normally start in ``PENDING_APPROVAL`` and require
       an administrator to run ``pvxcert --approve``.
   * - ``authnkrb``
     - **Kerberos authenticator**: requests a certificate using a
       Kerberos ticket obtained via ``kinit``.  PVACMS verifies the
       ticket with its Kerberos keytab; certificates are issued directly
       to ``VALID`` without administrator approval.
   * - ``authnldap``
     - **LDAP authenticator**: requests a certificate by authenticating
       against a Lightweight Directory Access Protocol (LDAP) directory.
       Certificates are issued directly to ``VALID`` without
       administrator approval.
   * - ``pvxperf``
     - Benchmark that measures GET throughput and latency over Channel
       Access, the pvAccessCPP and pvxs PVAccess implementations, Secure
       PVAccess, and Secure PVAccess with certificate status monitoring.

**From p4p** (optional, step 4):

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Tool
     - Purpose
   * - ``pvagw``
     - PVAccess Gateway: bridges two PVA network segments, with
       optional TLS on either or both sides.

The full command-line reference (usage strings, all flags, examples) is
in :doc:`/user-manual/cli`.

Standing up Secure PVAccess for development
--------------------------------------------

Running Secure PVAccess end-to-end requires three things a programmer sets
up themselves: a running PVACMS instance, certificate keychains for each
process, and verification that the certificates are valid.  This is
distinct from the operator quick-start recipes in the User Manual because
you are building and configuring the infrastructure, not just deploying
a pre-packaged system.

Step 1: Build and start PVACMS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

PVACMS must be running before any certificate can be issued.  Build
pvxs-cms (see :doc:`building`), then start the server.  For
development, the minimal invocation auto-generates a self-signed
certificate authority, an administrator keychain, and a SQLite
certificate database:

.. code-block:: shell

   pvacms --certs-dont-require-approval \
          --acf pvacms.acf \
          --cert-db pvacms.db

The ``--certs-dont-require-approval`` flag bypasses the
``PENDING_APPROVAL`` gate so certificates become ``VALID`` immediately,
which saves a manual approval for every new certificate during
development.  Remove it in production.

The start-up banner includes the full identifier of the certificate
authority, which the authenticators need in step 2:

.. code-block:: text

   | Issuer SKID                           : a63069fad41ee40ae04a54554d952755ba38997b

``pvacms.acf`` is a standard EPICS Access Security File that controls
who may perform administrative operations, such as approving and
revoking.  If the file does not exist when PVACMS starts, PVACMS creates
it with a policy that lets only certificates with the common name
``admin``, issued by this certificate authority, write.  To use your own
policy, write the file before you start PVACMS.  A minimal development
ACF that allows any ``x509``-authenticated client to write:

.. code-block:: text

   ASG(DEFAULT) {
       RULE(0, READ)
       RULE(1, WRITE) {
           METHOD("x509")
       }
   }

See :doc:`/user-manual/pvacms` for the full set of ``pvacms`` options
and production ACF examples.

Step 2: Obtain certificates for your processes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Each process that uses TLS needs a PKCS#12 keychain file containing its
certificate, its private key, and the certificate authority chain.  Use
the appropriate ``authnxxx`` tool to request a certificate from PVACMS.
For a keychain that does not yet hold the certificate authority, name the
authority with ``--issuer`` or ``EPICS_PVA_AUTH_ISSUER``, giving the
``Issuer SKID`` from the PVACMS banner in full:

.. code-block:: shell

   export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

   # Client certificate: written to $EPICS_PVA_TLS_KEYCHAIN
   # (default ${XDG_CONFIG_HOME}/pva/1.5/client.p12)
   authnstd -u client -n myapp -o mysite.example.com

   # Server or IOC certificate: written to $EPICS_PVAS_TLS_KEYCHAIN
   # (default ${XDG_CONFIG_HOME}/pva/1.5/server.p12)
   authnstd -u ioc -n myioc -o mysite.example.com

Each ``authnxxx`` invocation:

1. Generates or reuses the key pair already in the keychain file.
2. Submits a certificate creation request to PVACMS.
3. Receives the signed certificate and writes it, together with the
   certificate authority chain, into the keychain file.

If the keychain already holds a certificate that has not expired, the tool
keeps it and logs a warning; pass ``--force`` to request a new one.

The required bag layout and X.509 extensions are specified in
:doc:`/protocol-spec/spva` §4.1 and §4.2.  The ``authnxxx`` tools are
a convenience: certificates can equally be created manually when
PVACMS is not available, using OpenSSL or Java keytool as shown below.
See :doc:`cert-management` for the programmatic C++ flow.

.. _manual_keychain_creation:

Creating keychain files manually (without PVACMS)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use this procedure when you do not have a PVACMS instance, are
integrating with an existing public key infrastructure, or are writing
tests that need certificates without standing up a full Secure PVAccess
infrastructure.

.. note::

   Certificates created this way carry no ``SPvaCertStatusURI``
   extension, so pvxs subscribes to no certificate status PV for them,
   and revocation and renewal (the ``renewal_due`` flag and the
   ``PENDING_RENEWAL`` status) do not apply to them.  This is acceptable
   for development and testing.

**Using OpenSSL**

*Step 1. Create a development certificate authority:*

.. code-block:: shell

   openssl genrsa -out ca.key 4096
   openssl req -new -x509 -days 3650 -key ca.key \
       -subj "/CN=SPVA Dev Root CA/O=dev.example.com" \
       -addext "basicConstraints=critical,CA:TRUE" \
       -addext "keyUsage=critical,cRLSign,keyCertSign" \
       -addext "subjectKeyIdentifier=hash" \
       -out ca.crt

*Step 2. Issue a client certificate:*

.. code-block:: shell

   openssl genrsa -out client.key 2048
   openssl req -new -key client.key \
       -subj "/CN=myapp/O=dev.example.com" -out client.csr
   openssl x509 -req -days 365 -in client.csr \
       -CA ca.crt -CAkey ca.key -CAcreateserial \
       -extfile <(printf '%s\n' \
           'basicConstraints=CA:FALSE' \
           'keyUsage=critical,digitalSignature' \
           'extendedKeyUsage=clientAuth' \
           'subjectKeyIdentifier=hash' \
           'authorityKeyIdentifier=keyid:always,issuer:always') \
       -out client.crt

*Step 3. Issue a server certificate:*

.. code-block:: shell

   openssl genrsa -out server.key 2048
   openssl req -new -key server.key \
       -subj "/CN=myserver/O=dev.example.com" -out server.csr
   openssl x509 -req -days 365 -in server.csr \
       -CA ca.crt -CAkey ca.key -CAcreateserial \
       -extfile <(printf '%s\n' \
           'basicConstraints=CA:FALSE' \
           'keyUsage=critical,digitalSignature,keyEncipherment' \
           'extendedKeyUsage=serverAuth' \
           'subjectKeyIdentifier=hash' \
           'authorityKeyIdentifier=keyid:always,issuer:always') \
       -out server.crt

*Step 4. Issue an IOC certificate (client and server):*

An IOC acts as both a TLS server (serving PVs) and a TLS client
(connecting to PVACMS for certificate status).  It requires both
``clientAuth`` and ``serverAuth`` in Extended Key Usage:

.. code-block:: shell

   openssl genrsa -out ioc.key 2048
   openssl req -new -key ioc.key \
       -subj "/CN=myioc/O=dev.example.com" -out ioc.csr
   openssl x509 -req -days 365 -in ioc.csr \
       -CA ca.crt -CAkey ca.key -CAcreateserial \
       -extfile <(printf '%s\n' \
           'basicConstraints=CA:FALSE' \
           'keyUsage=critical,digitalSignature,keyEncipherment' \
           'extendedKeyUsage=clientAuth,serverAuth' \
           'subjectKeyIdentifier=hash' \
           'authorityKeyIdentifier=keyid:always,issuer:always') \
       -out ioc.crt

*Step 5. Assemble into PKCS#12:*

.. code-block:: shell

   # Identity keychain (private key, certificate, and certificate authority chain)
   openssl pkcs12 -export \
       -name "myapp" \
       -inkey client.key -in client.crt -certfile ca.crt \
       -passout pass:mypassword \
       -out client.p12

   # Trust anchor only (no private key), for clients that need only the
   # certificate authority
   openssl pkcs12 -export -nokeys \
       -in ca.crt -passout pass: -out ca-trust.p12

To use a password-protected keychain, append ``;`` and the password to the
keychain variable, for example
``EPICS_PVA_TLS_KEYCHAIN="client.p12;mypassword"``.  A pvxs client whose
keychain holds no certificate, such as ``ca-trust.p12``, uses TLS with
server-only authentication.

*Step 6. Verify:*

.. code-block:: shell

   openssl pkcs12 -in client.p12 -nokeys -passin pass:mypassword \
       2>/dev/null | openssl x509 -noout -text | grep -A4 "Key Usage"

   # Or print the certificate details with pvxcert, which asks for the
   # password (-p)
   pvxcert -f client.p12 -p

``pvxcert`` prints the certificate details and, because a certificate made
this way names no status PV, reports its online status as not configured:

.. code-block:: text

   Enter password:
   Certificate Details:
   ============================================

   Certificate ID : bab03eef:252600878489203341948303452696675477337691541509
   Entity Subject : CN=myapp, O=dev.example.com
   Issuer Subject : CN=SPVA Dev Root CA, O=dev.example.com
   Valid From     : 2026-12-14 17:01:37 UTC
   Expires On     : 2027-12-14 17:01:37 UTC
   --------------------------------------------
   Primary Root CA         : CN=SPVA Dev Root CA, O=dev.example.com
   Online Certificate Status:
   ============================================
   Not configured: Failed to find Certificate-Status-PV extension in certificate.

----

**Using Java keytool**

Java keytool can create PKCS#12 keystores natively (``-storetype PKCS12``).
Java finds a certificate authority in a PKCS#12 file only when the file
marks it as trusted, and Phoebus also trusts the authorities in the chain of
the file's private key.  keytool marks the certificate authority it imports
in step 5, as the ``authnxxx`` tools do.  The OpenSSL identity keychain
above carries the authority in its key's chain, so Phoebus trusts it; the
OpenSSL trust anchor file marks nothing, so Java finds no certificate in it
unless you add ``-jdktrust anyExtendedKeyUsage`` (OpenSSL 3.2 or later).

*Step 1. Create a certificate authority key pair:*

.. code-block:: shell

   keytool -genkeypair \
     -alias ca \
     -keyalg RSA -keysize 4096 \
     -dname "CN=SPVA Dev Root CA, O=dev.example.com" \
     -validity 3650 \
     -ext "bc:critical=ca:true" \
     -ext "ku:critical=keyCertSign,cRLSign" \
     -storetype PKCS12 \
     -keystore ca.p12 \
     -storepass capassword \
     -keypass capassword

*Step 2. Export the certificate authority certificate:*

.. code-block:: shell

   keytool -exportcert \
     -alias ca \
     -keystore ca.p12 \
     -storepass capassword \
     -rfc \
     -file ca.crt

*Step 3. Generate the entity key pair and certificate signing request:*

.. code-block:: shell

   # Client keystore
   keytool -genkeypair \
     -alias client \
     -keyalg RSA -keysize 2048 \
     -dname "CN=myapp, O=dev.example.com" \
     -validity 365 \
     -storetype PKCS12 \
     -keystore client.p12 \
     -storepass clientpass \
     -keypass clientpass

   keytool -certreq \
     -alias client \
     -keystore client.p12 \
     -storepass clientpass \
     -keypass clientpass \
     -file client.csr

*Step 4. Sign the request with the correct extensions:*

For a client certificate (``clientAuth`` only):

.. code-block:: shell

   keytool -gencert \
     -alias ca \
     -keystore ca.p12 \
     -storepass capassword \
     -keypass capassword \
     -infile client.csr \
     -outfile client-signed.crt \
     -rfc \
     -validity 365 \
     -ext "bc:critical=ca:false" \
     -ext "ku:critical=digitalSignature" \
     -ext "eku=clientAuth"

For a server certificate (``serverAuth`` only), change ``eku``:

.. code-block:: shell

   -ext "ku:critical=digitalSignature,keyEncipherment" \
   -ext "eku=serverAuth"

For an IOC certificate (both roles):

.. code-block:: shell

   -ext "ku:critical=digitalSignature,keyEncipherment" \
   -ext "eku=clientAuth,serverAuth"

keytool adds the subject key identifier and authority key identifier
extensions itself, as the OpenSSL steps above do explicitly.

*Step 5. Import the certificate authority and the signed certificate into the keystore:*

.. code-block:: shell

   # Import the certificate authority as a trusted certificate
   keytool -importcert \
     -alias ca \
     -keystore client.p12 \
     -storepass clientpass \
     -file ca.crt \
     -noprompt

   # Import the signed certificate (replaces the self-signed stub)
   keytool -importcert \
     -alias client \
     -keystore client.p12 \
     -storepass clientpass \
     -keypass clientpass \
     -file client-signed.crt \
     -noprompt

*Step 6. Verify:*

.. code-block:: shell

   keytool -list -v -keystore client.p12 -storepass clientpass

Step 3: Verify and manage certificates
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use ``pvxcert`` to confirm that a certificate is ``VALID`` before
starting your processes:

.. code-block:: shell

   # Show a keychain's certificate and its live status
   pvxcert -f "${XDG_CONFIG_HOME:-$HOME/.config}/pva/1.5/server.p12"

   # Show the live status of a certificate by its identifier (issuer:serial)
   pvxcert 27975e6b:07246297371190731775

   # Approve a pending certificate (if --certs-dont-require-approval is not set)
   pvxcert --approve 27975e6b:07246297371190731775

   # Revoke a certificate
   pvxcert --revoke 27975e6b:07246297371190731775

``pvxcert --review-pending`` and ``pvxcert --review-issued`` go through
certificates one at a time; see :doc:`/user-manual/cli` for them and for
the exit codes of ``pvxcert``.

Listing certificates
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``pvxcert --list`` prints every certificate the certificate manager holds.
Without it you would have to know a certificate's identifier before you could
ask about it, which leaves no way to find one you have not been told about.

.. code-block:: shell

   # Every certificate, as an aligned table
   pvxcert --list

   # For a spreadsheet or a script
   pvxcert --list --format=csv
   pvxcert --list --format=json

The table is written to standard output and everything else to standard error,
so ``pvxcert --list | ...`` carries only the table.

The columns are the certificate identifier, what the certificate is for, its
subject, its status, when it expires, when it was issued, when its status last
changed, when it must be renewed by, and the request identifier.  As the
administrator, the table looks like this:

.. code-block:: text

   Certificate                    Type       Subject                                                                                    Status            Expires                  Issued                   Status changed           Renew by                 Request
   a63069fa:10725356834836835769  CLIENT     CN=alice,O=host.example.org,C=US                                                           PENDING_APPROVAL  2027-06-14 16:13:04 UTC  2026-12-14 16:13:04 UTC  2026-12-14 16:13:04 UTC  2027-06-14 16:13:04 UTC  SEJYGWCM57PBEPN7
   a63069fa:14865779474896448473  IOC        CN=PVACMS Service,OU=EPICS PVA Certificate Management Service,O=certs.epics.org,C=US       VALID             2030-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2030-12-14 16:12:56 UTC
   a63069fa:04178412689859943452  CLIENT     CN=admin,C=US                                                                              VALID             2027-06-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2027-06-14 16:12:56 UTC
   a63069fa:07309106434483814638  CERT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID             2030-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2030-12-14 16:12:56 UTC
   a63069fa:07309106434483814638  ROOT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID             2030-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2030-12-14 16:12:56 UTC  SELF

What the certificate is for is one word:

.. list-table::
   :widths: 18 82
   :header-rows: 1

   * - Value
     - Meaning
   * - ``ROOT_AUTH``
     - The facility root, an authority that issued itself.
   * - ``CERT_AUTH``
     - An authority: the certificate may sign other certificates.
   * - ``IOC``
     - Serves and connects.
   * - ``SERVER``
     - Serves only.
   * - ``CLIENT``
     - Connects only.
   * - ``UNKNOWN``
     - None of the above, including a certificate issued before the kind was
       recorded.

Signing is decided before serving, so an authority that is also allowed to
serve and to connect still reads as an authority.

A root has no request identifier to show, so that column says where the root
came from instead: ``SELF`` for one this manager holds and issued, ``EXTERN``
for one it only trusts, and ``EXTERN OCSP`` when that root names a responder to
answer for its standing.

The subject is rendered in one canonical order, ``CN``, then the organisational
units, then ``O``, then ``C``, whatever order the certificate itself carries,
so the same identity always reads the same way and the text can be pasted into
an access security file. A certificate naming a unit inside another unit shows
each of them, innermost first, as in
``CN=visitor,OU=staff,OU=beamline,O=lbnl,C=US``. Parts the certificate does not
carry are left out rather than shown empty.

The request identifier is shown only to an administrator, and is empty for
everyone else. It is a search key: an administrator who has been sent one uses
it to find the row, reads the subject and the dates, and then decides. It is
not a token that approves anything by itself.

Only a request waiting for approval has one. A request that site configuration
sends straight to valid has none, and neither has one made by any authenticator
other than the standard one. Asking again for a request that is still waiting
returns the identifier already issued rather than a new one.

The identifier is 16 characters drawn from the digits and the letters less
``I``, ``L``, ``O`` and ``U``, the four a reader mistakes for ``1``, ``1``,
``0`` and ``V``. The requester sees it in four groups of four, as in
``SEJY-GWCM-57PB-EPN7``, and the listing shows it whole, as in
``SEJYGWCM57PBEPN7``.

It reaches the requester encrypted to the key that asked and signed by the
certificate authority.  Before it decrypts anything, the requesting tool
checks the signature against the matching certificate authority the
keychain already holds or, if it holds none, against the one delivered in
the reply, once that one matches the issuer named with ``--issuer`` or
``EPICS_PVA_AUTH_ISSUER``.
What that establishes is narrow: an identifier arrives only if the key in
the request was the key the authority answered, so a key substituted in
transit produces no identifier and no approval request rather than a silent
success. It does not make the rest of the exchange confidential, it is not
a secret once it has been emailed, and it cannot make an administrator
compare it.

Rows come back with the most recently created certificate first, and the
trust anchor row (``ROOT_AUTH``) last.  A root that this manager issued
appears twice: as its own certificate (``CERT_AUTH``) and as the trust
anchor.  That order is the server's, and ``pvxcert`` prints it unchanged.
The time a row was created is recorded once and never updated, so an update
does not move a row out from under someone about to act on it. A certificate
loaded from a keychain file rather than issued here has no knowable creation
time, so its start of validity is used.

Every date is written year first and in UTC, as ``2026-08-01 10:31:21 UTC``,
always 23 characters. Written that way a date sorts chronologically as plain
text and can be compared without being parsed. A date the certificate manager
does not hold is left blank rather than shown as an epoch.

Narrowing the list
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``--where`` takes an expression meant to be read aloud:

.. code-block:: shell

   pvxcert --list --where "state:PENDING_APPROVAL"
   pvxcert --list --where "state:VALID|PENDING and org:SLAC"
   pvxcert --list --where "not state:REVOKED and expires_before:'2026-07-31 10:31:21'"
   pvxcert --list --where "(org:SLAC or org:LBNL) and unit:beamline and expires_before:30d"

A test is ``field:value``, split at the first colon so a value may contain
colons - a certificate identifier and a clock time both do. Several values for
one field are separated by ``|`` and mean any of them. Tests join with ``and``,
``or`` and ``not``, and group with brackets; ``not`` binds tightest, then
``and``, then ``or``, which is how the words group when the expression is read
aloud. The joining words, the field names, the status names, and the values
ignore case.

The fields are ``id``, ``serial``, ``issuer``, ``name``, ``org``, ``unit``,
``country``, ``state``, ``type``, and the dates ``issued``, ``expires``,
``renew_by`` and ``changed``.  Each date also has a ``_before`` and an
``_after`` form: ``issued_before``, ``issued_after``, ``expires_before``,
``expires_after``, ``renew_before``, ``renew_after``, ``changed_before`` and
``changed_after``.

Comparisons are separate field names rather than operators inside a test.
``expires_before:`` reads better than a symbol, and the symbols one would use
are also shell metacharacters.

A value containing a space is quoted. ``*`` matches any run of characters and
``\*`` is a literal asterisk. A value wrapped in slashes is a regular
expression.

A certificate may name more than one organisational unit, so ``unit:`` matches
when any one of them does. Since the units are read innermost first and each
encloses the one before it, ``unit:beamline`` finds a certificate for
``OU=staff,OU=beamline`` as well as one for ``OU=beamline`` alone: naming an
outer unit finds everyone under it. ``not unit:beamline`` means none of the
certificate's units is the beamline. See :ref:`naming a unit inside another unit <nested_organizational_units>`.

Dates are ``YYYY-MM-DD`` or ``YYYY-MM-DD HH:MM:SS`` in Coordinated Universal
Time, and a bare date matches that whole day. A period is a number and a unit
letter, and its direction follows the field, so ``expires_before:30d`` means
thirty days from now and ``issued_after:7d`` means seven days ago. A period
without a unit letter is refused, because a bare number would otherwise be read
as minutes. Note that ``M`` is months and ``m`` is minutes.

``--pending`` stands for ``state:PENDING_APPROVAL``, and ``--expiring 30d`` for
``expires_before:30d and state:VALID``. Combining either with ``--where`` is
refused rather than guessed at.

The expression is read before ``pvxcert`` opens a connection, so a typing
mistake costs no round trip. Every message says what is wrong, shows the
expression with a caret under the place, and says what to do:

.. code-block:: text

   I cannot understand the filter at position 16:

     state:VALID and orgg:SLAC
                     ^

   There is no field called "orgg".
   Did you mean "org"?
   Fields: id, serial, issuer, name, org, unit, country, state, issued, expires,
   renew_by, changed, and the before and after forms such as expires_before.

The expression applies to ``--list`` and ``--review-issued``; with any other
operation, ``pvxcert`` exits 3.  The standing views below take no arguments.

Standing views for a display
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A display that keeps a list open all day wants it to update itself, which a
command that runs once cannot do. Three channels carry the same table and
re-send it whenever it changes, so a display tool can subscribe to one and
needs no support written for it:

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Channel
     - Who may read it
     - What it shows
   * - ``CERT:LIST:ALL``
     - everyone
     - every certificate
   * - ``CERT:LIST:PENDING_APPROVAL``
     - administrators only
     - certificates awaiting a decision, including the request identifier
   * - ``CERT:LIST:EXPIRING``
     - everyone
     - certificates expiring inside the server's window

``CERT`` above is the configured prefix.  Each view also answers under an
issuer-qualified name, such as ``CERT:LIST:a63069fa:ALL``; use that form
when more than one PVACMS is reachable.  The window the expiring view uses
is set by ``EPICS_PVACMS_CERT_LIST_EXPIRY_WINDOW``, in seconds, thirty
days by default, and is stated in that view's column label, as in
``Expires (within 30 days)``.

The channels take no arguments. A display tool can parse only a field clause
out of a channel name, so there is nowhere to put one; anything needing a
parameter goes to the one-shot RPC that ``--list`` calls, ``CERT:LIST``,
which takes the expression in ``query.where``.

Each view sends every matching row rather than a page at a time, because a
display filters in a script over the table it already holds and a page would
let a search see one page only. A burst of changes is collapsed into one or
two posts rather than one per change; a change is delayed by that, never
dropped.  ``EPICS_PVACMS_CERT_LIST_MIN_POST_INTERVAL`` sets the shortest gap
between posts, 2 seconds by default.

The certificate identifier column is exactly the form a status channel name
accepts, so a display can build ``CERT:STATUS:`` plus that column and write a
decision to it.

Once processes have ``VALID`` certificates and PVACMS is reachable,
TLS connections are established automatically by the library.  No
application code changes are needed to enable secure transport.  See
:doc:`applications` for the programming cookbook.
