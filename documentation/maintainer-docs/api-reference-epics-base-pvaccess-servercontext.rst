.. _maintainer_api_reference_epics_base_pvaccess_servercontext:

epics::pvAccess::ServerContext
==============================

``epics::pvAccess::ServerContext`` is a running PVA server.
``ServerContext::create()`` starts one with the providers named in
``EPICS_PVAS_PROVIDER_NAMES``, unless its ``Config`` lists providers. The
server shuts down on ``shutdown()`` or when you release the last reference to
it.

.. doxygenclass:: epics::pvAccess::ServerContext
   :project: EPICS_BASE
   :members:
   :no-link:
