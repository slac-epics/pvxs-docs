.. _maintainer_api_reference_epics_base_nt_ntfield:

epics::nt::NTField
==================

``epics::nt::NTField`` is a single instance, from ``NTField::get()``, that tests
whether a field is one of the standard structures (enumerated, timeStamp,
alarm, display, alarmLimit, control) and creates the enumerated, timeStamp,
alarm, display and control structures.

.. doxygenclass:: epics::nt::NTField
   :project: EPICS_BASE
   :members:
   :no-link:
