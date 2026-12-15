.. _maintainer_api_reference_epics_base_pvaccess_channel:

epics::pvAccess::Channel
========================

``epics::pvAccess::Channel`` is the handle that
``ChannelProvider::createChannel()`` returns, through which you start
operations: ``createChannelGet()``, ``createChannelPut()``,
``createChannelPutGet()``, ``createChannelRPC()``, ``createMonitor()``,
``createChannelArray()``, ``createChannelProcess()`` and ``getField()``. Client
and server providers each return their own implementation, and a channel
accepts these calls while disconnected.

.. doxygenclass:: epics::pvAccess::Channel
   :project: EPICS_BASE
   :members:
   :no-link:
