.. _maintainer_api_reference_epics_base_pvaclient_pvaclientdata:

epics::pvaClient::PvaClientData
===============================

``epics::pvaClient::PvaClientData`` is the base of ``PvaClientGetData``,
``PvaClientPutData`` and ``PvaClientMonitorData``. It holds an operation's
``PVStructure`` and the ``BitSet`` of changed fields, and reads the ``value``
field as a double, a string or an array of either, and the ``alarm`` and
``timeStamp`` fields.

.. doxygenclass:: epics::pvaClient::PvaClientData
   :project: EPICS_BASE
   :members:
   :no-link:
