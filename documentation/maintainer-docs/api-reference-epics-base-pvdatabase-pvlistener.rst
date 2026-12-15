.. _maintainer_api_reference_epics_base_pvdatabase_pvlistener:

epics::pvDatabase::PVListener
=============================

``epics::pvDatabase::PVListener`` is a ``PVRecordClient`` that learns of
changes to a record: ``dataPut()`` for each modified field it listens to,
``beginGroupPut()`` and ``endGroupPut()`` around a group of puts, and
``unlisten()`` when its connection to the record ends. Register it with
``PVRecord::addListener()``.

.. doxygenclass:: epics::pvDatabase::PVListener
   :project: EPICS_BASE
   :members:
   :no-link:
