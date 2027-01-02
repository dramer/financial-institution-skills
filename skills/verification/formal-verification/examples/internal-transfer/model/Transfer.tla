------------------------------ MODULE Transfer ------------------------------
(* Three requests move the same amount from one account. "first" and "retry"  *)
(* share a key. Any request can crash before it commits, or lose its reply,   *)
(* and then try again. A commit is one step: the model assumes that the       *)
(* database makes it atomic.                                                  *)
EXTENDS Integers

CONSTANTS LockAccount,    \* read the balance only while holding its lock
          ClaimKeyFirst,  \* reserve the key before doing anything else
          MaxOpening, MaxAmount, MaxAttempts

Requests == {"first", "retry", "other"}
KeyOf == [first |-> "k1", retry |-> "k1", other |-> "k2"]
Keys == {"k1", "k2"}

VARIABLES opening, amount, source, destination, posted, keyState, lock, step, seen, attempts
vars == <<opening, amount, source, destination, posted, keyState, lock, step, seen, attempts>>

Init ==
  /\ opening \in 0..MaxOpening
  /\ amount \in 1..MaxAmount
  /\ source = opening
  /\ destination = 0
  /\ posted = [k \in Keys |-> 0]
  /\ keyState = [k \in Keys |-> "free"]
  /\ lock = "free"
  /\ step = [r \in Requests |-> "start"]
  /\ seen = [r \in Requests |-> 0]
  /\ attempts = [r \in Requests |-> 1]

Goto(r, s) == step' = [step EXCEPT ![r] = s]

(* A request that finds its key held by another waits, as a unique index does. *)
Start(r) ==
  /\ step[r] = "start"
  /\ IF keyState[KeyOf[r]] = "saved"
       THEN Goto(r, "done") /\ UNCHANGED keyState
       ELSE /\ ClaimKeyFirst => keyState[KeyOf[r]] = "free"
            /\ Goto(r, "read")
            /\ IF ClaimKeyFirst THEN keyState' = [keyState EXCEPT ![KeyOf[r]] = r]
                                ELSE UNCHANGED keyState
  /\ UNCHANGED <<opening, amount, source, destination, posted, lock, seen, attempts>>

Read(r) ==
  /\ step[r] = "read"
  /\ LockAccount => lock = "free"
  /\ lock' = IF LockAccount THEN r ELSE lock
  /\ seen' = [seen EXCEPT ![r] = source]
  /\ Goto(r, "decide")
  /\ UNCHANGED <<opening, amount, source, destination, posted, keyState, attempts>>

Unlock(r) == lock' = IF lock = r THEN "free" ELSE lock
Release(r) == keyState' = [keyState EXCEPT ![KeyOf[r]] = IF @ = r THEN "free" ELSE @]

Commit(r) ==
  /\ step[r] = "decide" /\ seen[r] >= amount
  /\ source' = source - amount
  /\ destination' = destination + amount
  /\ posted' = [posted EXCEPT ![KeyOf[r]] = @ + 1]
  /\ keyState' = [keyState EXCEPT ![KeyOf[r]] = "saved"]
  /\ Unlock(r) /\ Goto(r, "replying")
  /\ UNCHANGED <<opening, amount, seen, attempts>>

Refuse(r) ==
  /\ step[r] = "decide" /\ seen[r] < amount
  /\ Unlock(r) /\ Release(r) /\ Goto(r, "done")
  /\ UNCHANGED <<opening, amount, source, destination, posted, seen, attempts>>

Reply(r) ==
  /\ step[r] = "replying" /\ Goto(r, "done")
  /\ UNCHANGED <<opening, amount, source, destination, posted, keyState, lock, seen, attempts>>

(* Before the commit everything is undone. After it, only the reply is lost. *)
CrashAndRetry(r) ==
  /\ step[r] \in {"read", "decide", "replying"} /\ attempts[r] < MaxAttempts
  /\ attempts' = [attempts EXCEPT ![r] = @ + 1]
  /\ Unlock(r) /\ Release(r) /\ Goto(r, "start")
  /\ UNCHANGED <<opening, amount, source, destination, posted, seen>>

Finished == (\A r \in Requests : step[r] = "done") /\ UNCHANGED vars

Next ==
  \/ \E r \in Requests : Start(r) \/ Read(r) \/ Commit(r) \/ Refuse(r) \/ Reply(r) \/ CrashAndRetry(r)
  \/ Finished

Spec == Init /\ [][Next]_vars

Conserved == source + destination = opening
PostedOnce == \A k \in Keys : posted[k] <= 1
WithinLimit == source >= 0
=============================================================================
