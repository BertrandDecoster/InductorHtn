//
//  PlanCosts.h
//  InductorHtn
//
//  What a plan costs, and the order of several plans.
//
//  A ruleset says what can be done and holds no cost. The host gives one function per operator: its
//  time, who it keeps busy, and what each one spends (life...). An operator without a function never
//  stops anything: CheckRuleset() names it once, when the ruleset is loaded, and the plans that use it
//  rank after the plans whose cost is fully known.
//
//  A plan lists its operators only, so a ruleset can start each method with a marker that says it was
//  used: m2_travel(ann, park), the method and its number of subtasks (docs/upgrades/query-tracing.md).
//  Nobody performs a marker: it costs 0, needs no function, and is not a step.
//
#pragma once
#include <functional>
#include <map>
#include <memory>
#include <string>
#include <vector>
#include "HtnPlanner.h"

class HtnRuleSet;
class HtnTerm;
class HtnTermFactory;

// The cost of one operator
struct OperatorCost
{
    double time;                                                // In steps: one tile walked, never a tick
    std::vector<std::string> busy;                              // Whose clocks it takes
    std::vector<std::string> after;                             // Whose clocks it waits for, without taking them
    std::map<std::string, std::map<std::string, double>> spent; // Resource -> who -> how much

    OperatorCost() : time(0) {}
};

// The cost of a plan. Each character has a clock: two who work apart cost the longest of the two
struct PlanCost
{
    double time;                                                // Steps until the last one is done
    double work;                                                // Steps, one operator after the other
    std::map<std::string, std::map<std::string, double>> spent;
    std::map<std::string, double> clocks;
    int unpricedSteps;                                          // Steps of the plan without a cost, counted as free

    PlanCost() : time(0), work(0), unpricedSteps(0) {}
    // The price of everything: the sum of each resource by its weight. "time" is the weight of a step
    // (1 when not given); another resource without a weight counts for nothing
    double Value(const std::map<std::string, double> &weights) const;
    // An infinite cost: the ruleset allows the plan, the game sees no way to do it (no path on its map)
    bool IsInfinite() const;
};

struct RankedPlan
{
    size_t index;               // In the solutions given
    PlanCost cost;
    double value;
};

class PlanCosts
{
public:
    typedef std::map<std::string, double> Weights;
    // `op` is ground, `state` the facts just before it. Returns false when it can't tell the cost
    typedef std::function<bool(HtnTerm &op, HtnRuleSet &state, OperatorCost &cost)> Function;

    // `signature` is the operator's name and number of arguments: "opMoveTo/3"
    void Set(const std::string &signature, Function function) { m_functions[signature] = function; }

    // The ruleset's operators that have no function, sorted. Method markers need none
    std::vector<std::string> Missing(HtnPlanner &planner) const;
    // To call once, when a ruleset is loaded: logs one debug message if an operator has no function.
    // Returns the message, empty when plans can be ordered on their full cost
    std::string CheckRuleset(HtnPlanner &planner, const std::string &name) const;

    PlanCost Cost(HtnTermFactory *factory, HtnPlanner &planner, std::shared_ptr<HtnRuleSet> initialState,
                  const std::vector<std::shared_ptr<HtnTerm>> &operators) const;
    // Best first: the plans whose cost is fully known by their value, then the others by how many steps
    // have no cost (and by the value of what is known), then those of an infinite cost. Equal plans keep
    // the ruleset's order. Logs nothing. `beforePlan` is called before each plan's first operator: for a
    // host whose functions follow where everyone stands along the plan
    std::vector<RankedPlan> Rank(HtnTermFactory *factory, HtnPlanner &planner, std::shared_ptr<HtnRuleSet> initialState,
                                 const HtnPlanner::SolutionsType &solutions, const Weights &weights,
                                 const std::function<void()> &beforePlan = nullptr) const;

private:
    std::map<std::string, Function> m_functions;
};
