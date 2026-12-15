.. _maintainer_api_reference_epics_base_nt_ntenum:

epics::nt::NTEnum
=================

``epics::nt::NTEnum`` wraps a ``PVStructure`` of type ``epics:nt/NTEnum:1.0``:
an enumerated ``value`` (``index`` and ``choices``) with optional
``descriptor``, ``alarm`` and ``timeStamp`` fields. Build one with
``createBuilder()``, or check and wrap an existing structure with ``wrap()``.

.. doxygenclass:: epics::nt::NTEnum
   :project: EPICS_BASE
   :members:
   :no-link:
