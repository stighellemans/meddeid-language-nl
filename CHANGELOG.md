# Changelog

All notable user-visible changes are recorded here. This project follows
semantic versioning while pre-1.0 versions may still refine public contracts.

## [0.2.7] - 2026-12-14

- Mask a complete digit-led identifier after a numeric date when only its suffix was detected. Reprocess the original text to update stored detections.

## [0.2.6] - 2026-12-14

- Use the same Dutch age format for a birth date and a written age. For example, both now render as `[47 jaar]` when the birth date corresponds to 47 years at the document date.

## [0.2.5] - 2026-12-14

- Resolve overlapping detections before rendering, including repeated caregiver names and identifiers following numeric dates.
- Keep the returned category consistent when a degree sign marks a birth date.

## [0.2.4] - 2026-11-21

- Render event dates and clinical ages independently with the selected language profile.

- Added deterministic bracketed name aliases for `nl-BE` and `nl-NL`, using the existing name resources.
- Preserved UZA name-spelling v1 output, titles, initials, case, and safe label fallbacks. Requires core 0.2.4.

## [0.2.1] - 2026-09-05

- Enabled npm trusted publishing and refreshed citation metadata for the
  coordinated MedDeID suite 0.2.0 release.

## [0.2.0] - 2026-08-27

- Removed the manually incremented Dutch subannotation ruleset version;
  releases and Git history now provide its change history.
- Moved all preprocessing seeds outside the Dutch benchmark label namespace,
  added automatic profession handling, and retained both `province` and
  `region` because both occur in the decisive Dutch synthetic gold data.
- Connected Dutch date/age parsing and rendering to the suite-wide declarative
  age policy and added trusted full birth-date variants for `nl-BE` and `nl-NL`.

## [0.1.1] - 2026-08-17

- Published the first externally supported MedDeID Dutch language profile release.
- Added public installation, compatibility, licensing, and verification
  metadata.
- Established independent CI and immutable release artifacts.

For earlier migration history, consult the repository's Git history.
