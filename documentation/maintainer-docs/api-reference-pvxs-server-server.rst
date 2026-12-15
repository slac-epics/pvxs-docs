.. _maintainer_api_reference_pvxs_server_server:

pvxs::server::Server
====================

``pvxs::server::Server`` is a PVA server. Create it from a ``Config``, add
``SharedPV`` instances with ``addPV()`` or a ``Source`` with ``addSource()``,
then call ``start()``, or ``run()``, which blocks until ``interrupt()``,
``SIGINT`` or ``SIGTERM``. Every server holds a ``__builtin`` ``StaticSource``,
which ``addPV()`` uses, and a ``__server`` source for the ``server`` PV that
``pvlist`` and ``pvxlist`` read. ``reconfigure()`` stops the server, rebuilds it from a new
``Config`` with the same sources, and restarts it if it was running.
Destroying the last copy of a ``Server`` stops it.

.. doxygenclass:: pvxs::server::Server
   :members:
   :no-link:
