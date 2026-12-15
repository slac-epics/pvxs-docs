.. _maintainer_api_reference_epics_base_pvdatabase_scalaralarmsupport:

epics::pvDatabase::ScalarAlarmSupport
=====================================

``epics::pvDatabase::ScalarAlarmSupport`` sets a record's ``alarm`` field from
a numeric scalar ``value`` and the limits in a ``scalarAlarm`` structure
(``lowAlarmLimit``, ``lowWarningLimit``, ``highWarningLimit``,
``highAlarmLimit`` and ``hysteresis``), which ``scalarAlarmField()`` creates.
Call ``init()`` with the three fields, then ``process()`` each time the record
processes; ``process()`` returns true when it changed the alarm. ``create()``
writes ``ScalarAlarmSupport IS DEPRECATED`` to standard error.

.. doxygenclass:: epics::pvDatabase::ScalarAlarmSupport
   :project: EPICS_BASE
   :members:
   :no-link:
