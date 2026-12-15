.. _maintainer_api_reference_pvxs_server_staticsource:

pvxs::server::StaticSource
==========================

``pvxs::server::StaticSource`` maps PV names to ``SharedPV`` instances; one
``SharedPV`` can have several names. Pass ``source()`` to
``Server::addSource()``. Every ``Server`` already holds one, named
``__builtin``, which ``Server::addPV()`` uses.

.. doxygenstruct:: pvxs::server::StaticSource
   :members:
   :no-link:
