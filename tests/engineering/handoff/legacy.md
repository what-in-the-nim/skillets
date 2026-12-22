# Release checks

| Requirement | Behavior | Test |
| --- | --- | --- |
| BR-LIFE-08 | Shutdown finalizes active calls | test_shutdown |
| BR-BI-05 | A late acknowledgement cannot complete a newer reply | test_late_ack |
| BR-WH-14 | Competing end signals deliver one result | test_duplicate_end |
| BR-WH-14 | Concurrent hangups deliver one result | test_hangup_race |
