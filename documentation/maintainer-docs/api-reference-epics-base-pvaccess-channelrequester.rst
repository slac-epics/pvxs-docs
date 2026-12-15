.. _maintainer_api_reference_epics_base_pvaccess_channelrequester:

epics::pvAccess::ChannelRequester
=================================

``epics::pvAccess::ChannelRequester`` is the callback interface you pass to
``ChannelProvider::createChannel()``. ``channelCreated()`` reports the result
of the creation, at most once, and ``channelStateChange()`` reports each later
change of connection state. Each operation has its own requester, such as
``ChannelGetRequester``.

.. doxygenclass:: epics::pvAccess::ChannelRequester
   :project: EPICS_BASE
   :members:
   :no-link:
