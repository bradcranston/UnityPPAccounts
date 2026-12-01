"""17: $company from additional_details is blanked when it's a free-text note, not a company name."""
import sys
sys.path.insert(0, "/Users/bradleyjcranstonjr/Documents/Clients/Unity Printing/.claude/skills/unity-fm-patch/scripts")
from fmsteps import *

calc = """Let ( [
  ~note = JSONGetElementValid ( PrinterPresence::messageClean ; "payload.message.form_submission.fields.additional_details" ) ;
  ~v = Trim ( GetValue ( Substitute ( ~note ; "," ; ¶ ) ; 1 ) )
] ;
  // a note with no early comma is a message, not a company - PrintSmith's ship-to company column rejects long text
  If ( Length ( ~v ) > 40 ; "" ; ~v )
)"""

write_snippet("17-company-guard.xml", [
    comment("11/25/26 - bc: blank $company when additional_details is a note (order 7305RotaryYouth8 DataException)"),
    set_var("$company", calc),
])
