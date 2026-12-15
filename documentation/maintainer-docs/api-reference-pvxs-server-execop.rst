.. _maintainer_api_reference_pvxs_server_execop:

pvxs::server::ExecOp
====================

``pvxs::server::ExecOp`` is the handle for one execution of a GET, PUT or RPC.
Complete it with ``reply()``, ``reply(value)`` or ``error()``; ``onCancel()``
runs if the client cancels first.

.. doxygenstruct:: pvxs::server::ExecOp
   :members:
   :no-link:
