.. _maintainer_api_reference_pvxs_client_rpcbuilder:

pvxs::client::RPCBuilder
========================

``pvxs::client::RPCBuilder``, returned by ``Context::rpc()``, prepares an RPC.
Pass the argument ``Value`` to ``rpc(name, arg)``, or name arguments with
``arg()``: the client then sends an ``epics:nt/NTURI:1.0`` structure with
``path`` set to the PV name and the arguments in ``query``. Add a ``result()``
callback or wait on the ``Operation`` that ``exec()`` returns.

.. doxygenclass:: pvxs::client::RPCBuilder
   :members:
   :no-link:
