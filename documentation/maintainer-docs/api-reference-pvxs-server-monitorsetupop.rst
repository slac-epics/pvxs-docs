.. _maintainer_api_reference_pvxs_server_monitorsetupop:

pvxs::server::MonitorSetupOp
============================

``pvxs::server::MonitorSetupOp`` is the handle for a subscription that a
client sets up on a channel, passed to the ``ChannelControl::onSubscribe()``
handler. Call ``connect()`` with the data type to get the ``MonitorControlOp``,
whose queue starts stopped, or ``error()`` to refuse; releasing it without
either sends the client an error.

.. doxygenstruct:: pvxs::server::MonitorSetupOp
   :members:
   :no-link:
