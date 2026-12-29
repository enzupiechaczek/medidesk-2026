# Incident drill: medidesk-getTickets

1. I changed the DynamoDB table name in `medidesk-getTickets` from `MediDeskTable` to `MediDeskTablez` and deployed it, so `/tickets` returned "Internal server error" and CloudWatch logged an AccessDeniedException (not ResourceNotFoundException) at `lambda_function.py` line 7, because the Lambda role only has permission for the real table.
2. In CloudWatch, the Lambda Errors metric and the API Gateway 5XXError metric both rose above 0 during the drill.
3. I fixed it by restoring the table name to `MediDeskTable` and redeploying, and `/tickets` returned the ticket list again.