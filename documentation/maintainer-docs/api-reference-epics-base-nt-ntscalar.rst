.. _maintainer_api_reference_epics_base_nt_ntscalar:

epics::nt::NTScalar
===================

``epics::nt::NTScalar`` wraps a ``PVStructure`` of type
``epics:nt/NTScalar:1.0``: a scalar ``value`` with optional ``descriptor``,
``alarm``, ``timeStamp``, ``display`` and ``control`` fields. Build one with
``createBuilder()``, or check and wrap an existing structure with ``wrap()``.

.. doxygenclass:: epics::nt::NTScalar
   :project: EPICS_BASE
   :members:
   :no-link:
