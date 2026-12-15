.. _maintainer_api_reference_pvxs:

pvxs API Reference
==================

This page provides pvxs API reference extracted from the pvxs source
tree.

Use the per-symbol pages below for class and symbol documentation
rendered directly from Doxygen comments.

Public API
----------

.. toctree::
   :maxdepth: 1

   api-reference-pvxs-client-context
   api-reference-pvxs-client-config
   api-reference-pvxs-client-connectbuilder
   api-reference-pvxs-client-discoverbuilder
   api-reference-pvxs-client-getbuilder
   api-reference-pvxs-client-putbuilder
   api-reference-pvxs-client-monitorbuilder
   api-reference-pvxs-client-rpcbuilder
   api-reference-pvxs-client-requestbuilder
   api-reference-pvxs-client-result
   api-reference-pvxs-client-operation
   api-reference-pvxs-client-subscription
   api-reference-pvxs-server-server
   api-reference-pvxs-server-config
   api-reference-pvxs-server-sharedpv
   api-reference-pvxs-server-source
   api-reference-pvxs-server-staticsource
   api-reference-pvxs-server-connectop
   api-reference-pvxs-server-execop
   api-reference-pvxs-server-monitorsetupop
   api-reference-pvxs-server-monitorcontrolop
   api-reference-pvxs-server-monitorstat
   api-reference-pvxs-server-channelcontrol
   api-reference-pvxs-server-clientcredentials

Expert API
----------

.. warning::

   The Expert API is not intended for general use and can change
   incompatibly in a minor release. It exists only when you define
   ``PVXS_ENABLE_EXPERT_API`` before you include any pvxs header.

.. toctree::
   :maxdepth: 1

   api-reference-pvxs-configcommon
