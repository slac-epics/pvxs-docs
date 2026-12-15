.. _maintainer_api_reference_epics_base_nt_ntndarray:

epics::nt::NTNDArray
====================

``epics::nt::NTNDArray`` wraps a ``PVStructure`` of type
``epics:nt/NTNDArray:1.0``: an N-dimensional array as a union ``value`` of
scalar arrays, with ``codec``, ``compressedSize``, ``uncompressedSize``,
``dimension``, ``uniqueId``, ``dataTimeStamp`` and ``attribute`` fields, and
optional ``descriptor``, ``alarm``, ``timeStamp`` and ``display`` fields.

.. doxygenclass:: epics::nt::NTNDArray
   :project: EPICS_BASE
   :members:
   :no-link:
