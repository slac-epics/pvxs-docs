.. _maintainer_api_reference_epics_base_pvdatabase_pvrecordclient:

epics::pvDatabase::PVRecordClient
=================================

``epics::pvDatabase::PVRecordClient`` is the interface of code that uses a
record. Its one method, ``detach()``, runs when the record is removed.
Register it with ``PVRecord::addPVRecordClient()``.

.. doxygenclass:: epics::pvDatabase::PVRecordClient
   :project: EPICS_BASE
   :members:
   :no-link:
