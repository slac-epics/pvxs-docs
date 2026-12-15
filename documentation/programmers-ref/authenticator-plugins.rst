.. _programmers_authenticator_plugins:

Building Authenticator Plugins
==============================

PVACMS authenticators are C++ implementations that do two jobs:

* a user-facing executable creates a certificate creation request and
  sends it to PVACMS;
* PVACMS links the matching verifier so it can approve or reject that
  request when it arrives.

The existing authenticators are the templates:

* ``pvxs-cms/src/authn/std``: standard self-declared identity (Type 0),
  normally requiring administrator approval;
* ``pvxs-cms/src/authn/krb``: Kerberos-backed identity verification (Type 2);
* ``pvxs-cms/src/authn/ldap``: LDAP-backed identity verification (Type 2).

Build wiring
------------

Authenticator build fragments are included from
``pvxs-cms/src/authn/Makefile``. A new authenticator normally needs a new
subdirectory and a Makefile fragment modeled on the existing ones:

.. code-block:: make

   SRC_DIRS += $(AUTHN)/site

   PROD += authnsite
   authnsite_SRCS += authnsite.cpp
   authnsite_SRCS += authnsitemain.cpp
   authnsite_SRCS += configsite.cpp
   authnsite_SRCS += certstatusfactory.cpp
   authnsite_SRCS += certstatus.cpp
   authnsite_SRCS += certstatusmanager.cpp
   authnsite_SRCS += certfactory.cpp
   authnsite_SRCS += certrequestid.cpp
   authnsite_SRCS += certfilefactory.cpp
   authnsite_SRCS += p12filefactory.cpp
   authnsite_SRCS += auth.cpp
   authnsite_SRCS += configauthn.cpp
   authnsite_SRCS += ccrmanager.cpp
   authnsite_SRCS += cmsversion.cpp

   pvacms_SRCS += authnsite.cpp
   pvacms_SRCS += configsite.cpp

   authnsite_LIBS += pvxs Com
   authnsite_SYS_LIBS += site_dependency
   pvacms_SYS_LIBS += site_dependency

Then include that fragment from ``src/authn/Makefile`` behind a feature
flag if the authenticator depends on optional site libraries:

.. code-block:: make

   ifeq ($(PVXS_ENABLE_SITE_AUTH),YES)
   include $(AUTHN)/site/Makefile
   endif

Keep optional dependencies out of the default build unless every target
platform has them.

The ``Auth`` base class
-----------------------

Every authenticator subclasses
:doc:`cms::auth::Auth </maintainer-docs/api-reference-pvxs-cms-auth>`
(``pvxs-cms/src/authn/auth.h``). The members a subclass must implement are:

.. code-block:: c++

   namespace cms { namespace auth {

   class Auth {
    public:
       // type is the type string every request carries ("std", "krb", "ldap", ...).
       // verifier_fields names the members this authenticator adds under "verifier".
       Auth(const std::string &type,
            const std::vector<pvxs::Member> &verifier_fields);

       // --- called in the authenticator tool ---

       // Returns the subject and validity to request, or nullptr to request nothing.
       virtual std::shared_ptr<AuthnCredentials> getCredentials(
           const pvxs::client::Config &config, bool for_client = true) const = 0;

       // Builds the request from the credentials and the key pair.
       virtual std::shared_ptr<CertCreationRequest> createCertCreationRequest(
           const std::shared_ptr<AuthnCredentials> &credentials,
           const std::shared_ptr<KeyPair> &key_pair,
           const uint16_t &usage,
           const ConfigAuthN &config) const = 0;

       // --- called in PVACMS ---

       // Replaces config with this authenticator's configuration, read from the environment.
       virtual void fromEnv(
           std::unique_ptr<pvxs::client::Config> &config) = 0;

       // Checks a request of this type.  Return true to issue the certificate as VALID,
       // without administrator approval.  Return false, or throw, to refuse the request.
       // authorized_validity holds the requested not_after time: set it to the time by
       // which the holder must renew, or to 0 for no renewal date.
       virtual bool verify(pvxs::Value &ccr,
                           time_t &authorized_validity) const = 0;
   };

   }} // namespace cms::auth

PVACMS calls ``verify()`` for every request type except ``std``, and uses
``authorized_validity`` as the certificate's renewal date, capped at the
requested expiry.

PVACMS also calls these optional members of each registered authenticator:
``configure()`` after ``fromEnv()``, ``addOptions()`` to add the
authenticator's options to the ``pvacms`` command line,
``getOptionsPlaceholderText()`` and ``getOptionsHelpText()`` for
``pvacms --help``, and ``updateDefs()`` to add its settings to the effective
configuration that ``pvacms -v`` prints. The authenticator tool calls
``configure()`` too.

The tool's ``main()`` calls the ``cms::auth::runAuthenticator<ConfigT, AuthT>``
template, also in ``auth.h``. It reads ``ConfigT::fromEnv()``, calls a
``readParameters()`` function that you write to parse the command line, and
then reuses the keychain's key pair or creates one, sends the request, writes
the keychain, and with ``-D`` runs the renewal daemon. ``ConfigT`` derives from
``ConfigAuthN`` (``configauthn.h``), as ``ConfigStd`` does. Declare
``readParameters()`` in namespace ``cms::auth``, as ``authnstdmain.cpp`` does:

.. code-block:: c++

   namespace cms { namespace auth {

   // Returns 0 to continue, -1 to exit with status 0, or another value to exit with that status.
   int readParameters(int argc, char *argv[], ConfigSite &config,
                      bool &verbose, bool &debug, uint16_t &cert_usage,
                      bool &daemon_mode, bool &force);

   }} // namespace cms::auth

   int main(int argc, char *argv[]) {
       return cms::auth::runAuthenticator<cms::auth::ConfigSite, cms::auth::AuthNSite>(argc, argv);
   }

Registration in PVACMS
-----------------------

PVACMS discovers verifiers through a static registrar placed in the
authenticator's ``.cpp`` file. The convention is a file-scope struct
whose constructor calls ``AuthRegistry::instance().registerAuth()``
(``authregistry.h``):

.. code-block:: c++

   // In authnsite.cpp, compiled into both authnsite and pvacms
   #define PVXS_SITE_AUTH_TYPE "site"

   struct AuthNSiteRegistrar {
       AuthNSiteRegistrar() {
           AuthRegistry::instance().registerAuth(
               PVXS_SITE_AUTH_TYPE,
               std::unique_ptr<cms::auth::Auth>(new AuthNSite()));
       }
   } auth_n_site_registrar;

List this file in both ``authnsite_SRCS`` and ``pvacms_SRCS`` in the
Makefile, so the registrar runs in both the tool process and the PVACMS
process.

Adding to the creation reply
----------------------------

An authenticator may put its own members into the reply PVACMS sends back, for
anything the requester has to be handed at issue time. Three virtual functions
carry it, all with do-nothing defaults, so an authenticator that wants none of
this writes none of them and the reply is unchanged.

.. code-block:: c++

   // What to add. Returning nothing leaves the reply exactly as it was.
   std::vector<Member> responseFields() const override;

   // Runs in PVACMS, after the fixed reply fields are set and before it is sent.
   void fillCreateResponse(const Value &ccr, Value &reply,
                           const CreateResponseContext &context) const override;

   // Runs in the requesting process, and only when the reply carries the member.
   void handleCreateResponse(const Value &reply,
                             const std::shared_ptr<KeyPair> &key_pair,
                             const CertData &held_before_request,
                             const std::string &expected_issuer_id) const override;

The members are placed under an ``authenticator`` member beside the fixed ones,
so a client that knows nothing of them sees a reply it still understands.

``CreateResponseContext`` carries the request identifier and the certificate
authority's private key, and deliberately not the certificate database. What to
record is PVACMS's decision, so an authenticator compiled into a client tool
never has to link it.

Only the standard authenticator uses this. It adds
``request_id`` and ``signature``, both byte arrays, to hand a requester the
verifiable request identifier described in :ref:`pvxcert`. Declaring the
members does not mean every reply fills them: a request that is not waiting for
approval leaves both empty, and the requesting side treats that as nothing to do.

Type 0: self-declared identity
------------------------------

A Type 0 authenticator, like ``authnstd``, carries no proof of identity: its
``verifier`` substructure is empty (``verifier_fields_`` is an empty vector).

PVACMS sends only the ``std`` type to administrator approval. It does not call
``verify()`` for a ``std`` request, and issues the certificate as
``PENDING_APPROVAL``, or as ``VALID`` when PVACMS runs with
``--certs-dont-require-approval`` (or the flag for that usage) or when the
most recent certificate with the same subject was approved. PVACMS calls
``verify()`` for every other type and refuses the request unless ``verify()``
returns ``true``, so a new authenticator cannot leave the decision to an
administrator.

Boilerplate shared by all types
-------------------------------

An authenticator whose subject comes from the command line and the
environment, as ``authnstd``'s does, can fill its credentials from
``ConfigAuthN``:

.. code-block:: c++

   std::shared_ptr<AuthnCredentials> AuthNSite::getCredentials(
       const client::Config &config, bool for_client) const
   {
       // ConfigAuthN::fromAuthEnv() reads EPICS_PVA_AUTH_* (EPICS_PVAS_AUTH_* for a
       // server), defaulting the name to the logged-in user and the organization to
       // the host name.
       const auto &cfg = dynamic_cast<const ConfigSite &>(config);

       auto creds = std::make_shared<AuthnCredentials>();
       creds->name              = for_client ? cfg.name : cfg.server_name;
       creds->organization      = for_client ? cfg.organization : cfg.server_organization;
       creds->organization_unit = for_client ? cfg.organizational_unit
                                             : cfg.server_organizational_unit;
       creds->country           = for_client ? cfg.country : cfg.server_country;

       const time_t now = time(nullptr);
       creds->not_before = now;
       // not_after = 0 lets PVACMS choose the validity.
       creds->not_after  = (cfg.cert_validity_mins > 0)
                           ? now + cfg.cert_validity_mins * 60
                           : 0;
       return creds;
   }

Every type calls the base-class ``createCertCreationRequest()``, which fills in
the common request fields from the credentials and key pair. Type-specific
code then adds its verifier fields:

.. code-block:: c++

   std::shared_ptr<CertCreationRequest> AuthNSite::createCertCreationRequest(
       const std::shared_ptr<AuthnCredentials> &credentials,
       const std::shared_ptr<KeyPair> &key_pair,
       const uint16_t &usage,
       const ConfigAuthN &config) const
   {
       // Fills type, usage, pub_key, the subject, not_before, not_after,
       // no_status, and config_uri_base.
       auto ccr = Auth::createCertCreationRequest(
           credentials, key_pair, usage, config);
       // Add this type's fields under ccr->ccr["verifier.*"] here.
       return ccr;
   }

Type 1: independently verifiable token
--------------------------------------

A Type 1 authenticator embeds a payload in the request that PVACMS can verify
without contacting any external service, for example a signature over the
request fields made with a site signing key.

This pattern suits automated provisioning, such as continuous integration
pipelines, where you can give the tool side a signing key and configure the
matching public key in PVACMS. Your site provides the two key functions in the
following example; ``CertFactory::sign()`` and ``CertFactory::verifySignature()``
in ``certfactory.h`` sign and verify bytes with an OpenSSL key.

Tool side: sign the request fields
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Add a ``signature`` field to ``verifier_fields_``:

.. code-block:: c++

   AuthNSiteType1::AuthNSiteType1()
       : Auth("site1", {pvxs::Member(pvxs::TypeCode::UInt8A, "signature")})
   {}

In ``createCertCreationRequest()``, sign a canonical representation of the
request and attach the signature:

.. code-block:: c++

   // Provided by your site.
   std::vector<uint8_t> signWithSiteKey(const std::string &data);
   bool verifyWithSitePublicKey(const std::string &data,
                                const std::vector<uint8_t> &signature);

   std::shared_ptr<CertCreationRequest> AuthNSiteType1::createCertCreationRequest(
       const std::shared_ptr<AuthnCredentials> &credentials,
       const std::shared_ptr<KeyPair> &key_pair,
       const uint16_t &usage,
       const ConfigAuthN &config) const
   {
       auto ccr = Auth::createCertCreationRequest(credentials, key_pair, usage, config);

       // ccrToString() is the protected Auth helper that writes the fields
       // verify() checks, in a fixed order.
       const auto signature = signWithSiteKey(ccrToString(ccr, usage));
       ccr->ccr["verifier.signature"] =
           pvxs::shared_array<const uint8_t>(signature.begin(), signature.end());

       return ccr;
   }

PVACMS side: check the signature against the configured public key
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: c++

   bool AuthNSiteType1::verify(pvxs::Value &ccr, time_t &authorized_validity) const
   {
       // Rebuild the canonical string from the request, and check the signature.
       const auto signature = ccr["verifier.signature"].as<pvxs::shared_array<const uint8_t>>();
       if (!verifyWithSitePublicKey(ccrToString(ccr),
                                    std::vector<uint8_t>(signature.begin(), signature.end())))
           return false;  // PVACMS refuses the request

       // Require renewal within 30 days. PVACMS caps this at the requested expiry.
       authorized_validity = time(nullptr) + 30 * 24 * 60 * 60;
       return true;  // PVACMS issues the certificate as VALID
   }

Type 2: authority-verifiable token
----------------------------------

A Type 2 authenticator embeds a token that PVACMS checks against an external
identity authority. PVACMS runs ``verify()`` for each request:

* The Kerberos verifier checks the service ticket with the PVACMS keytab and
  does not contact the key distribution center.
* The LDAP verifier reads the user's public key from the LDAP server, so
  PVACMS must be able to reach that server.

The Kerberos authenticator, in ``pvxs-cms/src/authn/krb/authnkrb.cpp``, is the
reference implementation.

Tool side: get a service ticket
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``AuthNKrb`` declares two byte-array verifier fields, ``token`` and ``mic``.
Its ``createCertCreationRequest()`` calls ``gss_init_sec_context()`` to get a
service ticket for the PVACMS service principal, ``pvacms/cluster@<realm>``,
and ``gss_get_mic()`` to compute a message integrity code over the public key,
then stores both in the request:

.. code-block:: c++

   cert_creation_request->ccr["verifier.token"] = token_bytes;
   cert_creation_request->ccr["verifier.mic"]   = mic_bytes;

PVACMS side: accept the ticket with the keytab
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``AuthNKrb::verify()``:

#. Refuses the request if no keytab is configured (``KRB5_KTNAME``).
#. Acquires the credentials of the PVACMS service principal from the keytab.
#. Accepts the ticket in ``verifier.token`` with ``gss_accept_sec_context()``.
#. Refuses the request unless the ticket's principal is the request's
   ``name@organization``, the request names no organizational unit and no
   country, and ``not_before`` is earlier than the end of the ticket's
   lifetime.
#. Sets the renewal date to the end of the ticket's lifetime.
#. Verifies ``verifier.mic`` over the public key with ``gss_verify_mic()``.
#. Returns ``true``, so PVACMS issues the certificate as ``VALID``.

Operational behavior
--------------------

Authenticator tools should support the same options as the built-in tools:

* ``-u`` / ``--cert-usage`` selects ``client``, ``server``, or ``ioc`` usage;
* ``-n`` / ``--name`` sets the certificate common name, where the identity
  source allows it;
* ``-t`` / ``--time`` sets the requested validity;
* ``-i`` / ``--issuer`` names the PVACMS that issues the certificate. A first
  request names it by its full 40-digit Issuer SKID, or through
  ``EPICS_PVA_AUTH_ISSUER``, unless the keychain already holds that authority;
* ``--cert-pv-prefix`` selects the PVACMS PV prefix;
* ``-D`` / ``--daemon`` keeps the tool running to renew the certificate when
  PVACMS sets ``renewal_due``, and exits with status 15 when the certificate
  has no renewal date before its expiry;
* ``--force`` replaces a certificate that has not expired, which the tool
  otherwise keeps;
* ``-s`` / ``--no-status`` asks for a certificate without status monitoring.

Testing
-------

Test both halves. A useful test matrix is:

* request generation rejects missing or inconsistent identity inputs;
* the PVACMS verifier rejects a tampered verifier payload;
* a successful request issues a certificate with the expected subject and
  usage;
* renewal works when the existing certificate is past its renewal date;
* the authenticator is absent from the build when its feature flag is not
  enabled.

For an end-to-end test, build PVACMS with the authenticator, start it, and
request a certificate with the new tool.
