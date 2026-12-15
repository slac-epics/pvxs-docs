.. _maintainer_api_reference_pvxs_client_discoverbuilder:

pvxs::client::DiscoverBuilder
=============================

``pvxs::client::DiscoverBuilder``, returned by ``Context::discover()``,
prepares an operation that reports PVA servers through its callback: a server
that starts sending beacons (``Discovered::Online``) or stops
(``Discovered::Timeout``). With ``pingAll(true)`` the client also searches for
servers instead of only waiting for their beacons. The ``Operation`` that
``exec()`` returns never completes; it runs until you cancel or release it.

.. doxygenclass:: pvxs::client::DiscoverBuilder
   :members:
   :no-link:
