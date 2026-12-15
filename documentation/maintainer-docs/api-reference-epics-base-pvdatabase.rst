.. _maintainer_api_reference_epics_base_pvdatabase:

epics-base: epics::pvDatabase
=============================

This namespace contains the EPICS pvDatabase API: memory-resident records,
each holding a top-level ``PVStructure`` under a record name that is also its
channel name, served to pvAccess by the ``local`` channel provider.

Use the pages below for canonical, linkable class documentation rendered
from epics-base Doxygen comments.

Public API
----------

.. toctree::
   :maxdepth: 1

   api-reference-epics-base-pvdatabase-pvdatabase
   api-reference-epics-base-pvdatabase-channelproviderlocal
   api-reference-epics-base-pvdatabase-localchannelproviderfactory
   api-reference-epics-base-pvdatabase-pvrecordstructure
   api-reference-epics-base-pvdatabase-pvlistener
   api-reference-epics-base-pvdatabase-pvrecordclient
   api-reference-epics-base-pvdatabase-scalaralarmsupport

Expert API
----------

.. warning::

   Expert API is a pvxs term for definitions that are not intended for
   general use and can change incompatibly in a minor release.

epics-base has no Expert API.
