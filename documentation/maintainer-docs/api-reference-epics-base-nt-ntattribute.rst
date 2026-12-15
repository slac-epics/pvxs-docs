.. _maintainer_api_reference_epics_base_nt_ntattribute:

epics::nt::NTAttribute
======================

``epics::nt::NTAttribute`` wraps a ``PVStructure`` of type
``epics:nt/NTAttribute:1.0``: a ``name`` and a ``value`` of any type, with
optional ``tags``, ``descriptor``, ``alarm`` and ``timeStamp`` fields. Build
one with ``createBuilder()``, or check and wrap an existing structure with
``wrap()``.

.. doxygenclass:: epics::nt::NTAttribute
   :project: EPICS_BASE
   :members:
   :no-link:
