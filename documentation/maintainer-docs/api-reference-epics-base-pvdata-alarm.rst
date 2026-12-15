.. _maintainer_api_reference_epics_base_pvdata_alarm:

epics::pvData::Alarm
====================

``epics::pvData::Alarm`` holds the values of an alarm structure: ``severity``,
``status`` and ``message``. Use it with ``PVAlarm`` to copy those values to and
from the ``alarm`` field of a ``PVStructure``.

.. doxygenclass:: epics::pvData::Alarm
   :project: EPICS_BASE
   :members:
   :no-link:
