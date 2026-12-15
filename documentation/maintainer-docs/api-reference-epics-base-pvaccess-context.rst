.. _maintainer_api_reference_epics_base_pvaccess_context:

epics::pvAccess::Context
========================

``epics::pvAccess::Context`` is an internal interface through which pvAccess
transports reach the client or server context that owns them: its timer,
transport registry, configuration, channels and search transport. epics-base
does not install its header, ``pv/remote.h``.

.. doxygenclass:: epics::pvAccess::Context
   :project: EPICS_BASE
   :members:
   :no-link:
