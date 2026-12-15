.. _maintainer_api_reference_epics_base_pvdatabase_pvrecordstructure:

epics::pvDatabase::PVRecordStructure
====================================

``epics::pvDatabase::PVRecordStructure`` is the ``PVRecordField`` of a
structure field of a record; one exists for each structure field of the
record's top-level ``PVStructure``. ``getPVRecordFields()`` returns its
subfields and ``getPVStructure()`` its data.

.. doxygenclass:: epics::pvDatabase::PVRecordStructure
   :project: EPICS_BASE
   :members:
   :no-link:
