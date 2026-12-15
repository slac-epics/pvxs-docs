.. _maintainer_api_reference_epics_base_pvaclient_pvaclientgetrequester:

epics::pvaClient::PvaClientGetRequester
=======================================

``epics::pvaClient::PvaClientGetRequester`` is the optional callback interface
of a ``PvaClientGet``, set with ``PvaClientGet::setRequester()``. You must
implement ``getDone()``; ``channelGetConnect()`` does nothing unless you
override it.

.. doxygenclass:: epics::pvaClient::PvaClientGetRequester
   :project: EPICS_BASE
   :members:
   :no-link:
