# meddeid-language-nl

Dutch language support for MedDeID. The package provides shared Dutch parsing
and rendering rules plus profile-scoped resources for Belgium (`nl-BE`) and
the Netherlands (`nl-NL`). Both profiles are designed for the same Dutch
recognizer model.

See the [suite architecture](https://stighellemans.github.io/meddeid/concepts/architecture/)
for how language profiles fit into inference, generation, and evaluation. This
repository is authoritative for Dutch behavior and lookup-resource provenance.

## Installation

```bash
pip install meddeid-language-nl
```

## Usage

```python
from meddeid_language_nl import get_profile

profile = get_profile("nl-NL")
spans = profile.post_process_spans(raw_spans, text, metadata)
run_manifest["language_profile"] = profile.manifest()
```

The Dutch profile returns sorted, disjoint spans against the original text.
Overlapping name fragments form one span. When a full numeric date and the
following identifier share a boundary, the profile separates them at the
whitespace. Ambiguous overlaps are masked as a single span, with identifiers
taking precedence over dates and organizations. The CPU renderer still
rejects overlapping annotations supplied directly by callers.

The profile manifest records the profile contract together with the SHA-256
digest and value count of each lookup file. Generation, training, inference,
and evaluation runs can therefore identify the exact locale resources used.

The package registers its profile provider in the
`meddeid.language_profiles` Python entry-point group. Other language packages
can implement the same provider interface without changing the inference
package.

Dutch date parsing and wording use the one age-granularity policy loaded by
the MedDeID engine. The package does not define separate Dutch age bands. It
also expands a trusted full `patient.birth_date` into bounded `nl-BE`/`nl-NL`
representations for deterministic span recovery.

## Subannotation capability

The same repository also contains optional JavaScript capabilities for
`nl-BE` and `nl-NL`. They share one rule engine while loading the selected
profile's names, addresses, and institutions. `meddeid-subannotate` dynamically
resolves the capability; the application itself remains language-neutral.

Install the published JavaScript capability from npm and select it in a
`meddeid-subannotate` workspace:

```bash
npm install --no-save @meddeid/language-nl@0.2.1
npm run profile -- set nl-BE nl-NL
npm run dev
```

The package registers both profiles through
`package.json#meddeid.subannotationProfiles`, so the application does not need
a Dutch-specific resolver branch or a module-path environment variable.

Capability developers can skip installation and persist a direct source path:

```bash
npm run profile -- set nl-NL \
  --module ../meddeid-language-nl/js/subannotation-nl-nl.js
```

The Python and JavaScript packages consume the same files under
`src/meddeid_language_nl/resources/<profile>/lookup`, so name, street,
locality, postal, and healthcare resources have authoritative, locale-scoped
copies and provenance records.

`meddeid-language-nl` is not a recognizer or model and does not include Belgian
DEDUCE. DEDUCE remains an independently licensed comparison system.

## Development

```bash
pip install -e '.[dev]'
pytest
```

Lookup provenance and source-specific terms are documented in
`src/meddeid_language_nl/resources/<profile>/lookup/SOURCES.md`.

## Licence

Code is AGPL-3.0-only, with incorporated MIT-licensed code identified in
`NOTICE`. Lookup resources retain the terms documented with their source
notice.

## Stable name aliases (Python 0.2.3)

The Python name provider uses the existing nl-BE / nl-NL first-name and
family-name resources. It does not download another name database. The shared
core renderer preserves recognized titles, initials and case. English profiles
also supply their own recognized suffixes and credentials.

```python
from meddeid_language_nl import pseudonymize_name_text

# Synthetic reproducibility fixture only; use a protected random key in production.
pseudonymize_name_text("Mark Peters", key=bytes(range(32)), scope="study-a")
# "[Hermela Verlaine]"
```

`pseudonymize_name_text()` returns a bracketed alias or `None` for an unsupported
shape. Callers must use the original entity label on `None`, never the source
name. The profile hook `replace_name()` returns the same body without brackets.
For HTTP inference, set `render.name_replacement` to true and pass the
patient ID in `render.pseudonymization_scope`. The gateway reads the mapping
key from its configured secret file. [Rendering guide](https://stighellemans.github.io/meddeid/workflows/rendering/)

The helper uses the supplied key and scope for deterministic component aliases. A lone given name or surname keeps its alias when rendered as part of a full name. A missing middle name omits only that component. Initials use the first letter of the corresponding alias. Include the study ID in the scope when a patient should receive study-specific aliases. The same alias or initial can refer to multiple people. Workers cache public catalog resources per profile. The JavaScript package exports subannotations separately.
