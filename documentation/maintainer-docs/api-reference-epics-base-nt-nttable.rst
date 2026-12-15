.. _maintainer_api_reference_epics_base_nt_nttable:

epics::nt::NTTable
==================

``epics::nt::NTTable`` wraps a ``PVStructure`` of type
``epics:nt/NTTable:1.0``: column ``labels`` and a ``value`` structure that
holds one scalar array per column, with optional ``descriptor``, ``alarm`` and
``timeStamp`` fields. Add columns with the builder's ``addColumn()``.

.. doxygenclass:: epics::nt::NTTable
   :project: EPICS_BASE
   :members:
   :no-link:
