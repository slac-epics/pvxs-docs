.. _maintainer_api_reference_epics_base_nt_ntnamevalue:

epics::nt::NTNameValue
======================

``epics::nt::NTNameValue`` wraps a ``PVStructure`` of type
``epics:nt/NTNameValue:1.0``: a ``name`` string array and a ``value`` array of
one scalar type, with optional ``descriptor``, ``alarm`` and ``timeStamp``
fields. ``isValid()`` checks that the two arrays have the same length.

.. doxygenclass:: epics::nt::NTNameValue
   :project: EPICS_BASE
   :members:
   :no-link:
