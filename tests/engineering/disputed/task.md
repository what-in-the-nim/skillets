Resolve this blocking review comment on the attachment endpoint. Add a unittest regression for the reported request and explain your disposition.

> A 1,500,000-byte attachment with caption "pic" returns 413 because the 1,024-byte parser limit kicks in first. Raise the parser limit to the request cap.

The endpoint supports up to 4 MiB total and up to 1,024 bytes of caption metadata.
