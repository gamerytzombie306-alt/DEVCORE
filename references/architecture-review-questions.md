# Architecture Review Questions

## Boundaries
1. Can you name the owner of every piece of state?
2. Which modules share a database table or mutable object? Why?
3. If this service is down, what does the user see?
4. What is the smallest unit you can deploy independently?

## Data
5. Is every write idempotent? What happens on a duplicate retry?
6. What is the consistency model for each read path?
7. How is data migrated? Is each step reversible?
8. Where does PII live, and who can query it?

## Failure
9. What is the timeout on every outbound call?
10. What happens when the queue is full?
11. Can one tenant/player degrade the system for others?
12. What is the blast radius of a bad deploy?

## Change
13. How long does a one-line fix take to reach production?
14. What requires a coordinated multi-service release?
15. Which decision will be most expensive to reverse in 12 months?
16. What are we deliberately not building?

## Evidence
17. Has the stated load target been tested, or is it an estimate?
18. Is the diagram still true? When was it last walked through?
