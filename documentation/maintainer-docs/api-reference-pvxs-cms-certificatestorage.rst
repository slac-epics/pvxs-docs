.. _maintainer_api_reference_pvxs_cms_certificatestorage:

cms::storage::CertificateStorage
================================

``cms::storage::CertificateStorage`` is the interface PVACMS keeps its
certificates through: the certificate records with their status, approval and
renewal dates, the request identifiers, and the queries behind the listings
and the status monitor. Its calls carry no signing keys, network messages or
database handles. PVACMS opens the provider that the ``PVXS_CMS_STORAGE`` build setting
compiles in with ``openCertificateStorage()``; the only provider, ``sqlite``,
takes the database file path.

.. doxygenclass:: cms::storage::CertificateStorage
   :project: PVXS_CMS
   :members:
   :undoc-members:
   :no-link:

``create()`` writes a certificate and its organizational units in one
transaction, and returns only after the commit. Before writing, it applies the
caller's ``CreationAdmission``: ``rejectMatchingSubjectIn()`` refuses a
certificate whose subject matches a stored certificate in one of the given
states, an empty list meaning every state, and ``allowSubjectOverlap()`` skips
that check. The serial number must be unique either way.

.. doxygenclass:: cms::storage::CreationAdmission
   :project: PVXS_CMS
   :members:
   :undoc-members:
   :no-link:

A failed ``create()`` throws ``CreationError``. ``failure()`` tells a refused
subject (``SubjectRejected``), a serial number already in use
(``SerialConflict``) and any other database failure (``StorageFailure``)
apart. ``outcome()`` is ``NotCommitted`` when the write began and was rolled
back, or never began, and ``Unconfirmed`` when that cannot be confirmed.

.. doxygenclass:: cms::storage::CreationError
   :project: PVXS_CMS
   :members:
   :undoc-members:
   :no-link:

To add a provider, implement this interface and ``openCertificateStorage()``
in a folder under ``src/storage`` in pvxs-cms, with a Makefile fragment that
names its sources; ``src/storage/README.md`` in pvxs-cms gives the steps.

.. doxygenfunction:: cms::storage::openCertificateStorage
   :project: PVXS_CMS
   :no-link:
