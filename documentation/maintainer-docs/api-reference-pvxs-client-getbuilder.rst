.. _maintainer_api_reference_pvxs_client_getbuilder:

pvxs::client::GetBuilder
========================

``pvxs::client::GetBuilder``, returned by ``Context::get()`` and
``Context::info()``, prepares a GET, or a GET_FIELD that returns only the type
(``info()``). Set the pvRequest and, optionally, a ``result()`` callback, then
call ``exec()``. Hold the ``Operation`` it returns until the operation
completes; releasing it cancels the operation.

.. doxygenclass:: pvxs::client::GetBuilder
   :members:
   :no-link:
