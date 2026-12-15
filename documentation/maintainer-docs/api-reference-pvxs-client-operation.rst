.. _maintainer_api_reference_pvxs_client_operation:

pvxs::client::Operation
=======================

``pvxs::client::Operation`` is the handle that ``exec()`` returns for a GET,
GET_FIELD, PUT, RPC or discover operation. Releasing the last reference cancels
the operation. For a GET, GET_FIELD, PUT or RPC built without a ``result()``
callback, ``wait()`` returns the result or throws the operation's error,
``Timeout`` or ``Interrupted``; with a callback, ``wait()`` throws
``std::logic_error``.

.. doxygenstruct:: pvxs::client::Operation
   :members:
   :no-link:
