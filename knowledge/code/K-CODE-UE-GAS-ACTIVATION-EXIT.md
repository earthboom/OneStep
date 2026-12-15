---
id: "K-CODE-UE-GAS-ACTIVATION-EXIT"
title: "Balance ability commitment, cancellation and prediction"
summary: "Trace admission, commitment and termination separately. Verify cancellation and server rejection before trusting a predicted success."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["UGameplayAbility","CanActivateAbility","CommitAbility","CancelAbility","EndAbility","UAbilityTask","Local Predicted","GAS","취소","쿨다운","종료 누락","비용"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS"]}
---

# Balance ability commitment, cancellation and prediction

## Guidance

Trace admission, commitment and termination separately. Verify cancellation and server rejection before trusting a predicted success.

CanActivateAbility tests admission. CommitAbility applies configured cost and cooldown on success. Define the exact commit point and handle failure before publishing success. UAbilityTask supports asynchronous work and ends with its ability. EndAbility closes normal execution. CancelAbility may be refused. Have normal and cancelled paths converge on cleanup of external timers, subscriptions and temporary presentation.

## Applicability and exceptions

Local Predicted starts locally with a server decision still pending. Document which side effects can be reversed. A cancellation request does not itself promise a refund or require a second end call.

## Checks

Compare rejected admission, failed commit, cancellation on either side of commit, normal finish and server correction. Check cost delta, cooldown, active tasks and the next activation independently.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Using Gameplay Abilities - lifecycle and execution policies](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-abilities-in-unreal-engine)
- [Epic Ability Tasks - completion and termination](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine)

See also [K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS](K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS.md).
