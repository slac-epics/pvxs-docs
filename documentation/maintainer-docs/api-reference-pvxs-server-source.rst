.. _maintainer_api_reference_pvxs_server_source:

pvxs::server::Source
====================

``pvxs::server::Source`` is the interface you implement to serve PVs by name.
A ``Server`` calls ``onSearch()`` with the names that clients search for,
``onCreate()`` when a client opens a channel, and ``onList()`` when a client
asks for the list of names. Add one with ``Server::addSource()``.

.. doxygenstruct:: pvxs::server::Source
   :members:
   :no-link:
