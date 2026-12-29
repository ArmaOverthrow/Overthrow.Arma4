# Deployments - Task Checklist

**Last Updated:** 2026-08-21\
**Progress:** 12/12 complete (100%)

---

## Original Implementation (COMPLETED)

All original implementation tasks have been completed. This feature was documented retrospectively.

- \[x\] ✅ Module framework (condition/spawning/behavior, prototype-clone, registry)
- \[x\] ✅ Evaluate→score→create loop with cost/chance/priority/max-instance filters
- \[x\] ✅ Proximity virtualization + vanilla persistence (self-spawn, eliminated-flag ordering) - Replaced in part (2026-12-29): a deployment activates once and no longer toggles on player proximity (`OVT_DeploymentComponent.c:290`). The virtualization core holds the groups (`OVT_InfantrySpawningDeploymentModule.c:569`), built by `virtualization/integration`
- \[x\] ✅ Three shipped configs (Town Patrol + two vehicle patrols); town-patrol migration from BaseUpgrades
- \[x\] ✅ Retrospective documentation created

---

## Enhancements (post-retrospective)

### 2026-08-21 — Town patrols sweep houses instead of standing on road corners

- \[x\] ✅ `OVT_EVirtualWaypointType.SEARCH` appended (core enum + `ValidateWaypointPlan` bound + `CreatePlannedWaypoint` → Search & Destroy prefab, radius `SEARCH_WAYPOINT_RADIUS_M` 15, hold from the plan; movement treats it as WAIT)
- \[x\] ✅ `OVT_PatrolType.TOWN_SWEEP` + `OVT_PatrolBehaviorDeploymentModule.BuildTownSweepPlan` — per-group roll: house route (`m_iSweepHouseCount` houses, nearest-neighbour from the group, 60–120 s hold each) or loose un-snapped ring (0.3–1.0 × the controller's authored `m_iTownRange`, sea corners road-snapped)
- \[x\] ✅ `OVT_VirtualPlanFactory.BuildSearchPlan` + `OrderNearestNeighbour` (pure, Logic-tier pinned)
- \[x\] ✅ `Deployment_TownPatrol.conf` → `TOWN_SWEEP`
- \[x\] ✅ Tests: Logic `SearchPlan`, `NearestNeighbourRoute` (new, green); Init `TownPatrolPlanCycles` updated (green); `compile-check.sh` OK - Removed in part (2026-12-29): the Init case `TownPatrolPlanCycles` was deleted by a8f2ce5d (2026-09-03). Both Logic cases remain
- \[x\] ✅ Relaxed search: `OVT_HouseSearchAI.c` (behaviour/activity/tree node), `AI/BehaviorTrees/Overthrow/{Waypoints/WP_HouseSearch,Waypoints/WP_HouseSearchMoveTo,Soldier/HouseSearch}.bt` (stand/walk/weapon down; WALK between houses), `OVT_AIWaypoint_HouseSearch.et`, `m_pHouseSearchWaypointPrefab` on the game mode; Init `…_HouseSearchWaypointResolves` green (all three trees load by GUID); author play-test: search posture confirmed right
- \[x\] ✅ Run the All suite before commit (single-case runs only so far; Workbench was open concurrently) - Completed (confirmed in code 2026-12-29: All group 600 cases green on 2026-09-03, `dev-ops/test-coverage/audit-2026-09-03.md:22`)

Human checks: Moved to context.md, Needs Human Verification (2026-12-29).

## Technical Debt

- ⏸️ Civilian reaction to a searching patrol (flee/cower) — deferred by author 2026-08-21, belongs to `virtualization/civilians` archetypes

## Future Enhancements

See `implementation.md` Future Enhancements. Headline items: fix the `m_mFactionDeployments` leak, set `m_iResourcesInvested`/`m_fThreatLevel` at creation, fix the world-time unit bugs, wire runtime condition evaluation, decide the BaseUpgrades migration's fate.

---

*This task file was created retrospectively. Add new tasks here when working on enhancements.*