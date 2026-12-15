.. _maintainer_api_reference_pvxs_client_putbuilder:

pvxs::client::PutBuilder
========================

``pvxs::client::PutBuilder``, returned by ``Context::put()``, prepares a PUT.
Give field values with ``set()``, or a ``build()`` callback that fills in the
value to send. With ``build()``, the client first fetches the present value and
passes it to the callback, unless you call ``fetchPresent(false)``. Add a
``result()`` callback or wait on the ``Operation`` that ``exec()`` returns;
releasing the ``Operation`` cancels the PUT.

.. doxygenclass:: pvxs::client::PutBuilder
   :members:
   :no-link:
