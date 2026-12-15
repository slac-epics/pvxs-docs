.. _maintainer_api_reference_pvxs_server_channelcontrol:

pvxs::server::ChannelControl
============================

``pvxs::server::ChannelControl`` is the handle a ``Source`` receives in
``onCreate()`` for a channel that a client opens. Accept the channel by
attaching handlers with ``onOp()`` (GET, PUT and GET_FIELD), ``onRPC()`` and
``onSubscribe()``; ``onClose()`` runs when the channel closes, and ``close()``
disconnects it.

.. doxygenstruct:: pvxs::server::ChannelControl
   :members:
   :no-link:
