.. _maintainer_api_reference_epics_base_pvaclient_pvaclientputrequester:

epics::pvaClient::PvaClientPutRequester
=======================================

``epics::pvaClient::PvaClientPutRequester`` is the optional callback interface
of a ``PvaClientPut``, set with ``PvaClientPut::setRequester()``. You must
implement ``putDone()``; ``channelPutConnect()`` and ``getDone()`` do nothing
unless you override them.

.. doxygenclass:: epics::pvaClient::PvaClientPutRequester
   :project: EPICS_BASE
   :members:
   :no-link:
