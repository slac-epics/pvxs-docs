.. _maintainer_api_reference_epics_base_pvaccess_channelget:

epics::pvAccess::ChannelGet
===========================

``epics::pvAccess::ChannelGet`` is the get operation that
``Channel::createChannelGet()`` returns. Each ``get()`` reports its result
through ``ChannelGetRequester::getDone()``; the requester owns the delivered
``PVStructure`` until the next ``get()`` or a disconnect.

.. doxygenclass:: epics::pvAccess::ChannelGet
   :project: EPICS_BASE
   :members:
   :no-link:
