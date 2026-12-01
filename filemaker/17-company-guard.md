# 17 — Ship-to company guard (`process data - individual`)

Order **7305RotaryYouth8** (Rotary District 7305 Youth Exchange, acct 24312, 11/25/26) came back from
PrintSmith as `org.hibernate.exception.DataException: could not execute statement`. Under
`#Address - ship`, step 125 sets `$company` to everything in the order's `additional_details` note up
to the first comma. This note had no commas, so all ~390 characters went to PrintSmith as
`shipToAddress.company`, and its database rejected the insert. The new step treats anything over
40 characters as a note and leaves `$company` blank. Short values such as "Acme Corp, 123 Main…"
still work as before.

Snippet: `17-company-guard.xml` (2 steps, built by `17-build-company-guard.py`, checked against the
10/22/26 Sandbox DDR). Step 125 is the same in the 10/29/26 live `PP_PS_API` DDR.

## Applied 11/25/26 via Genie: live PP_PS_API only

Genie job `wb_8d6b17125ebf4772b42a49a69df1168e` replaced step 125 with 2 steps (now rows 125–126;
script goes from 371 to 372 steps). Outcome `successful_unambiguous`, verified by re-reading the
script. Genie's validator rejected the multi-line calc with comments, so what's live is the same
logic on one line:

```
Let ( [ ~v = Trim ( GetValue ( Substitute ( JSONGetElementValid ( PrinterPresence::messageClean ; "payload.message.form_submission.fields.additional_details" ) ; "," ; ¶ ) ; 1 ) ) ] ; If ( Length ( ~v ) > 40 ; "" ; ~v ) )
```

**PP_PS_API_Sandbox is not patched yet.** It wasn't open. Use the paste steps below for it, or open
it and apply it with Genie.

## Manual install (Sandbox)

1. Open **process data - individual** in Script Workspace.
2. Find step **125**: `Set Variable [ $company; Value:GetValue ( Substitute ( JSONGetElementValid ( … additional_details … ) ; "," ; ¶ ) ; 1 ) ]`.
   It is directly under the `#Address - ship` comment, inside the `Else` of the FCB `If [ PrinterPresence::number = 22860 ]`.
3. Click step 125 and paste. You get 2 steps:
   - `# 11/25/26 - bc: blank $company when additional_details is a note …`
   - `Set Variable [ $company; Value:Let ( [ ~note = … ] ; If ( Length ( ~v ) > 40 ; "" ; ~v ) ) ]`
4. **Delete the old step 125**, which now sits right after the two pasted steps. Exactly one
   `Set Variable [ $company …` should be left in that block.
5. Save the script.
6. Re-run order 7305RotaryYouth8: find its PrinterPresence record and run
   `process data - individual` with the parameter `rerun`. The status should change to `sent`.

## Not changed

- **40 is a guess.** I don't know PrintSmith's exact column width for the ship-to company. If a real
  company name longer than 40 characters ever gets blanked, raise the limit.
- **`process data - do not use`** has the same old step. I left it alone because it isn't called.
- **Shipping for this order.** The `address` field says Export, PA, so the script picks
  "Customer Pickup", not "Pickup at Murrysville". The customer's note asks to combine this order with
  last week's order at Murrysville before 12/18, so staff need to read the note in PrintSmith.
