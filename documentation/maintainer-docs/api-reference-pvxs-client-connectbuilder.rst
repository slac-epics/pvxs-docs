.. _maintainer_api_reference_pvxs_client_connectbuilder:

pvxs::client::ConnectBuilder
============================

``pvxs::client::ConnectBuilder``, returned by ``Context::connect()``, adds a
PV to the client's channel cache ahead of the operations that use it. Set the
``onConnect()`` and ``onDisconnect()`` callbacks, then call ``exec()``. The
cache keeps the channel while you hold the returned ``Connect``, which you can
also poll with ``connected()``.

.. doxygenclass:: pvxs::client::ConnectBuilder
   :members:
   :no-link:
