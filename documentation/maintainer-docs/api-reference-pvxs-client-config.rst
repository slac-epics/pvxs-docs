.. _maintainer_api_reference_pvxs_client_config:

pvxs::client::Config
====================

``pvxs::client::Config`` holds the settings of a client ``Context``: the
search address list, the interfaces and the name servers, plus the ports,
timeout and TLS settings it inherits from ``pvxs::impl::ConfigCommon``.
``Config::fromEnv()`` reads them from the ``EPICS_PVA_*`` environment
variables, and ``build()`` creates the ``Context``. ``Context::reconfigure()``
applies only the TLS settings of a new ``Config``.

.. doxygenstruct:: pvxs::client::Config
   :members:
   :no-link:
