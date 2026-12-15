.. _maintainer_api_reference_pvxs_server_connectop:

pvxs::server::ConnectOp
=======================

``pvxs::server::ConnectOp`` is the handle for a GET, PUT or GET_FIELD that a
client sets up on a channel, passed to the ``ChannelControl::onOp()`` handler.
Call ``connect()`` with the data type, or ``error()`` to refuse; releasing it
without either sends the client an error. ``onGet()`` and ``onPut()`` receive
each execution.

.. doxygenstruct:: pvxs::server::ConnectOp
   :members:
   :no-link:
