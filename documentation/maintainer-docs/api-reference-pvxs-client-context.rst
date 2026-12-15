.. _maintainer_api_reference_pvxs_client_context:

pvxs::client::Context
=====================

``pvxs::client::Context`` is an independent PVA client and the entry point for
all client network operations: ``get()``, ``info()``, ``put()``, ``rpc()``,
``monitor()``, ``connect()`` and ``discover()`` each return a builder. Create
one with ``Context::fromEnv()`` or ``Config::build()``. ``close()``, which runs
automatically when the context is destroyed, aborts all operations and blocks
until callbacks in progress complete.

.. doxygenclass:: pvxs::client::Context
   :members:
   :no-link:
