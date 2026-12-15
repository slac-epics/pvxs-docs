.. _appendix:

Appendix
========

.. _expert_api:

API additions for Secure PVAccess
---------------------------------

Runtime reconfiguration
^^^^^^^^^^^^^^^^^^^^^^^

``reconfigure()`` applies a new configuration to a running client or server.
It is part of the public API and needs no ``PVXS_ENABLE_EXPERT_API``.

- :doc:`pvxs::server::Server </maintainer-docs/api-reference-pvxs-server-server>`
  (``reconfigure()``) stops the server, rebuilds it from the new
  configuration with the same sources, and restarts it if it was running.
  Every client connection, plain TCP and TLS, closes. It throws
  ``std::invalid_argument`` if the new configuration disables both the
  plaintext TCP listener and TLS. If building the new server fails, the server
  stays stopped and ``reconfigure()`` throws.
- :doc:`pvxs::client::Context </maintainer-docs/api-reference-pvxs-client-context>`
  (``reconfigure()``) applies only the TLS configuration, and only when the new
  configuration names a keychain. When the keychain's certificate loads and has
  not expired, the client closes its connections to servers and uses the new
  certificate, and its channels reconnect. Otherwise the client makes no
  further TLS connections. A client also calls ``reconfigure()`` with its own
  configuration two seconds after its certificate expires.

The following example switches a client to another keychain, where ``serv`` is
a running ``pvxs::server::Server``:

.. code-block:: c++

    // Initial client setup with certificate
    auto cli_conf(serv.clientConfig());
    cli_conf.tls_keychain_file = "client1.p12";
    auto cli(cli_conf.build());

    // Later reconfiguration with new certificate
    cli_conf = cli.config();
    cli_conf.tls_keychain_file = "client2.p12";
    cli.reconfigure(cli_conf);

ConfigCommon expert methods
^^^^^^^^^^^^^^^^^^^^^^^^^^^

The following methods on
:doc:`pvxs::impl::ConfigCommon </maintainer-docs/api-reference-pvxs-configcommon>`
are available when building with ``PVXS_ENABLE_EXPERT_API`` defined.
They provide programmatic access to private configuration fields that
control certificate status checking, stapling, request timeouts, PV
prefixes, and keychain passwords.

Certificate status checking
~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: c++

    void disableStatusCheck(const bool disable = true);
    bool isStatusCheckDisabled() const;

Disable or query certificate status checking. When disabled, the process does
not check its own certificate or its peers' certificates with PVACMS, so it
accepts a revoked certificate. The ``no_revocation_check`` token in
``EPICS_PVA_TLS_OPTIONS`` has the same effect.

.. code-block:: c++

    auto conf = pvxs::server::Config::fromEnv();
    conf.disableStatusCheck();  // disable status checking

Certificate stapling
~~~~~~~~~~~~~~~~~~~~

.. code-block:: c++

    void disableStapling(const bool disable = true);
    bool isStaplingDisabled() const;

Disable or query certificate status stapling. When disabled, servers do not staple
certificate status responses to TLS handshakes, and clients do not request stapled
status from servers.

.. code-block:: c++

    auto conf = pvxs::server::Config::fromEnv();
    conf.disableStapling();  // disable stapling

Own certificate status check
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: c++

    void disableOwnCertStatusCheck(const bool disable = true);
    bool isOwnCertStatusCheckEnabled() const;

Let a client use its certificate on TLS connections without first confirming
the certificate's status with PVACMS, in a context that has a ``pvas://`` name
server. The ``no_own_cert_status_check`` token in ``EPICS_PVA_TLS_OPTIONS`` has
the same effect; see :ref:`environment_variables`.

Request timeout and certificate PV prefix
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: c++

    void setRequestTimeout(const double timeout);
    double getRequestTimeout() const;
    void setCertPvPrefix(const std::string &prefix);
    std::string getCertPvPrefix() const;

The request timeout, in seconds, defaults to ``5.0``; no environment variable
sets it. The certificate PV prefix defaults to ``CERT``, and
``EPICS_PVA_CERT_PV_PREFIX`` (``EPICS_PVAS_CERT_PV_PREFIX`` for a server) sets
it. pvxs itself uses neither. The pvxs-cms tools use both for their requests to
PVACMS, and PVACMS publishes its PVs under the prefix.

Keychain password
~~~~~~~~~~~~~~~~~

.. code-block:: c++

    void setKeychainPassword(const std::string &pwd);
    std::string getKeychainPassword() const;

Set or query the password used to decrypt the PKCS#12 keychain file. This provides
a programmatic alternative to the ``;password`` postfix on ``EPICS_PVA_TLS_KEYCHAIN``.

.. code-block:: c++

    auto conf = pvxs::client::Config::fromEnv();
    conf.setKeychainPassword("my_password");

Wildcard PVs in PVACMS
^^^^^^^^^^^^^^^^^^^^^^

PVACMS serves one status PV for each certificate with
``pvxs::server::WildcardPV`` and ``pvxs::server::WildcardSource``, which match PV
names against patterns. These classes belong to pvxs-cms, not to the pvxs
library: ``pvxs-cms/src/pvacms/wildcardpv.h`` and ``wildcardpv.cpp`` define
them, and pvxs-cms builds them into ``pvacms`` and its tests without
installing them.

In a pattern, ``?`` matches one character and ``*`` matches any string. Each
run of ``?`` and each ``*`` becomes one parameter passed to the callbacks.
``WildcardSource::authorize()`` decides, for each client, whether a channel may
be created; ``onFirstConnect`` runs only for the first client of a name and
receives no credentials.

The following example serves ``WILDCARD:PV:<four characters>:<any string>``,
where ``serv`` is a ``pvxs::server::Server``:

.. code-block:: c++

    using namespace pvxs;
    using namespace pvxs::server;

    WildcardPV wildcard_pv(WildcardPV::buildReadonly());
    wildcard_pv.onFirstConnect([](WildcardPV &pv, const std::string &pv_name,
                                  const std::list<std::string> &parameters) {
        // The four characters, then the rest of the name
        auto it = parameters.begin();
        const std::string &id = *it++;
        const std::string &name = *it;

        auto value(nt::NTScalar{TypeCode::String}.create());
        value["value"] = id + "/" + name;
        if (pv.isOpen(pv_name)) {
            pv.post(pv_name, value);
        } else {
            pv.open(pv_name, value);
        }
    });
    wildcard_pv.onLastDisconnect([](WildcardPV &pv, const std::string &pv_name,
                                    const std::list<std::string> &) {
        pv.close(pv_name);
    });

    auto wildcard_source = WildcardSource::build();
    wildcard_source->add("WILDCARD:PV:????:*", wildcard_pv);
    serv.addSource("wildcard", wildcard_source);
