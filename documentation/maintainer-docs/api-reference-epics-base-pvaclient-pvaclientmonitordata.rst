.. _maintainer_api_reference_epics_base_pvaclient_pvaclientmonitordata:

epics::pvaClient::PvaClientMonitorData
======================================

``epics::pvaClient::PvaClientMonitorData`` holds the data that a
``PvaClientMonitor`` returns. It adds to ``PvaClientData`` the overrun
``BitSet``, which marks the fields that changed more than once.

.. doxygenclass:: epics::pvaClient::PvaClientMonitorData
   :project: EPICS_BASE
   :members:
   :no-link:
