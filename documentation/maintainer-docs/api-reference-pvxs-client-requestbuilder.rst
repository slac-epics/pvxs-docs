.. _maintainer_api_reference_pvxs_client_requestbuilder:

pvxs::client::RequestBuilder
============================

``pvxs::client::RequestBuilder``, returned by the static
``Context::request()``, composes a pvRequest without a network operation. Use
the ``field()``, ``record()`` and ``pvRequest()`` methods it shares with the
operation builders, then call ``build()`` to get the pvRequest ``Value``.

.. doxygenclass:: pvxs::client::RequestBuilder
   :members:
   :no-link:
