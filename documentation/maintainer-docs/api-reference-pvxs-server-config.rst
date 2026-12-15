.. _maintainer_api_reference_pvxs_server_config:

pvxs::server::Config
====================

``pvxs::server::Config`` holds the settings of a ``Server``: the interfaces it
binds, the client addresses it ignores and its beacon destinations, plus the
ports, timeout and TLS settings it inherits from ``pvxs::impl::ConfigCommon``.
``Config::fromEnv()`` reads them from the ``EPICS_PVAS_*`` and ``EPICS_PVA_*``
environment variables, ``Config::isolated()`` gives a loopback configuration
for tests, and ``build()`` creates the ``Server``.

.. doxygenstruct:: pvxs::server::Config
   :members:
   :no-link:
