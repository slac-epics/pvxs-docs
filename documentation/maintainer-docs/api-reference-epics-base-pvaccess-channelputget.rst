.. _maintainer_api_reference_epics_base_pvaccess_channelputget:

epics::pvAccess::ChannelPutGet
==============================

``epics::pvAccess::ChannelPutGet`` is the operation that
``Channel::createChannelPutGet()`` returns. ``putGet()`` puts data, processes
the record if the request asked for it, then gets data; ``getPut()`` and
``getGet()`` read the put and get structures without processing. Results
arrive through ``ChannelPutGetRequester``.

.. doxygenclass:: epics::pvAccess::ChannelPutGet
   :project: EPICS_BASE
   :members:
   :no-link:
