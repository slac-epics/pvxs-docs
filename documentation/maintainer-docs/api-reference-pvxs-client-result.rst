.. _maintainer_api_reference_pvxs_client_result:

pvxs::client::Result
====================

``pvxs::client::Result`` is what a ``result()`` callback receives: the
``Value`` an operation produced, or the exception it failed with. Calling it
returns the ``Value`` or rethrows the exception; ``error()`` tells you which
without throwing, and ``peerName()`` gives the server that sent the ``Value``.

.. doxygenclass:: pvxs::client::Result
   :members:
   :no-link:
