# Fingerprint of the local rehearsal (2026-12-12)

The full local rehearsal ran the system from 2014-01 to 2018-10 on the real data. It used
images built from the branch of PR #71, plus the fix of E-109 from PR #72 from 2018-01
onwards. The services had the sizes of an AWS build.

`fingerprint-local-2018-10.json` holds one hash per month, 2014-02 to 2018-10, for each of
these decisions of the system:

- the thresholds of each investor;
- the scores of the business value;
- the predictions (PD, LGD, expected return, passes);
- the purchases of the simulated investor;
- K and the notes of each investor.

The file holds no outcome and no return, so the clean test of the single measurement
stays unseen.

To compare a photo, run `fingerprint.sql` on its system database and compare it month by
month. Equal hashes mean the photo took exactly the same decisions, so the single
measurement would give the same result in both places. The first month that differs shows
where they diverge.

Floats are rounded to 9 decimal places. Models trained on different CPUs can differ in
the last digits; if hashes differ only in `predictions` and `scores`, compare the values
before concluding.

This reference was taken with the threshold aimed at K. D-317 aims it at 1.4 x K, so the
golden photo is built again and this reference is replaced by that of a new local
rehearsal with the same code before the photo is measured.
