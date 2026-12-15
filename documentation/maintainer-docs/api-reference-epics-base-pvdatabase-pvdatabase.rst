.. _maintainer_api_reference_epics_base_pvdatabase_pvdatabase:

epics::pvDatabase::PVDatabase
=============================

``epics::pvDatabase::PVDatabase`` is a database of ``PVRecord`` instances.
``getMaster()`` returns the master database; ``addRecord()``,
``removeRecord()``, ``findRecord()`` and ``getRecordNames()`` manage and look
up its records.

.. doxygenclass:: epics::pvDatabase::PVDatabase
   :project: EPICS_BASE
   :members:
   :no-link:
