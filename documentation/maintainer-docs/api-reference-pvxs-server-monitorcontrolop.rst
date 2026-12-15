.. _maintainer_api_reference_pvxs_server_monitorcontrolop:

pvxs::server::MonitorControlOp
==============================

``pvxs::server::MonitorControlOp`` is the handle for an active subscription,
returned by ``MonitorSetupOp::connect()``. Queue updates with ``post()``,
``tryPost()`` or ``forcePost()``, which differ only when the queue is full, and
end the subscription with ``finish()``, which releasing the handle also does.
``onStart()`` reports when the client pauses or resumes, and
``setWatermarks()`` with ``onHighMark()`` and ``onLowMark()`` reports
flow-control levels.

.. doxygenstruct:: pvxs::server::MonitorControlOp
   :members:
   :no-link:
