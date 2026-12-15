.. _maintainer_api_reference_pvxs_client_monitorbuilder:

pvxs::client::MonitorBuilder
============================

``pvxs::client::MonitorBuilder``, returned by ``Context::monitor()``, prepares
a subscription: the pvRequest, the ``event()`` callback that runs each time the
subscription queue becomes not empty, and which connection events join the
queue. By default ``Disconnect`` events are queued and ``Connected`` events are
not; change this with ``maskDisconnected()`` and ``maskConnected()``.
``exec()`` returns the ``Subscription``.

.. doxygenclass:: pvxs::client::MonitorBuilder
   :members:
   :no-link:
