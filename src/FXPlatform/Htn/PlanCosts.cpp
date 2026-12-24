//
//  PlanCosts.cpp
//  InductorHtn
//
#include <algorithm>
#include <cctype>
#include <cmath>
#include "FXPlatform/Logger.h"
#include "FXPlatform/Prolog/HtnRuleSet.h"
#include "FXPlatform/Prolog/HtnTerm.h"
#include "FXPlatform/Prolog/HtnTermFactory.h"
#include "HtnOperator.h"
#include "PlanCosts.h"

using namespace std;

static string Signature(const HtnTerm &term)
{
    return term.name() + "/" + to_string(term.arity());
}

// Not a step of the plan: a method's marker (m2_travel), or a scope mark of parallel()
static bool IsMarker(const HtnTerm &term)
{
    const string name = term.name();
    if(name == "beginParallel" || name == "endParallel") { return true; }

    size_t i = 1;
    while(i < name.size() && isdigit((unsigned char) name[i])) { ++i; }
    return name[0] == 'm' && i > 1 && i < name.size() && name[i] == '_';
}

// Infinity is a cost: the game sees no way to do it. A negative or undefined number is not
static bool IsUsable(const OperatorCost &cost)
{
    if(!(cost.time >= 0)) { return false; }
    for(const auto &resource : cost.spent)
    {
        for(const auto &paid : resource.second)
        {
            if(!(paid.second >= 0)) { return false; }
        }
    }
    return true;
}

double PlanCost::Value(const map<string, double> &weights) const
{
    auto timeWeight = weights.find("time");
    double stepWeight = timeWeight == weights.end() ? 1 : timeWeight->second;
    double value = stepWeight == 0 ? 0 : time * stepWeight;     // Never infinity * 0, which has no order
    for(const auto &resource : spent)
    {
        auto weight = weights.find(resource.first);
        if(weight == weights.end() || weight->second == 0) { continue; }
        for(const auto &paid : resource.second) { value += paid.second * weight->second; }
    }
    return value;
}

bool PlanCost::IsInfinite() const
{
    if(std::isinf(time)) { return true; }
    for(const auto &resource : spent)
    {
        for(const auto &paid : resource.second)
        {
            if(std::isinf(paid.second)) { return true; }
        }
    }
    return false;
}

vector<string> PlanCosts::Missing(HtnPlanner &planner) const
{
    vector<string> missing;
    planner.AllOperators([&](HtnOperator *op)
    {
        string signature = Signature(*op->head());
        if(!op->isHidden() && !IsMarker(*op->head()) && m_functions.find(signature) == m_functions.end()) { missing.push_back(signature); }
        return true;
    });
    sort(missing.begin(), missing.end());
    return missing;
}

string PlanCosts::CheckRuleset(HtnPlanner &planner, const string &name) const
{
    vector<string> missing = Missing(planner);
    if(missing.empty()) { return ""; }

    string message = "HTN costs: " + name + " has " + to_string(missing.size()) + " operator(s) without a cost function: ";
    for(size_t i = 0; i < missing.size(); ++i) { message += (i == 0 ? "" : ", ") + missing[i]; }
    message += ". The plans that use them rank after the others.\n";
    DebugLogMessage(0, TraceDetail::Normal, message.c_str());
    return message;
}

PlanCost PlanCosts::Cost(HtnTermFactory *factory, HtnPlanner &planner, shared_ptr<HtnRuleSet> initialState,
                         const vector<shared_ptr<HtnTerm>> &operators) const
{
    PlanCost total;
    // A copy: the caller's facts stay as they are
    shared_ptr<HtnRuleSet> state = initialState->CreateCopy();
    for(const shared_ptr<HtnTerm> &op : operators)
    {
        if(IsMarker(*op)) { continue; }

        OperatorCost cost;
        auto found = m_functions.find(Signature(*op));
        if(found == m_functions.end() || !found->second(*op, *state, cost) || !IsUsable(cost))
        {
            ++total.unpricedSteps;
        }
        else
        {
            double end = 0;
            for(const string &who : cost.busy) { end = max(end, total.clocks[who]); }
            for(const string &who : cost.after)
            {
                auto clock = total.clocks.find(who);
                if(clock != total.clocks.end()) { end = max(end, clock->second); }
            }
            end += cost.time;
            for(const string &who : cost.busy) { total.clocks[who] = end; }
            total.time = max(total.time, end);
            total.work += cost.time;
            for(const auto &resource : cost.spent)
            {
                for(const auto &paid : resource.second) { total.spent[resource.first][paid.first] += paid.second; }
            }
        }
        planner.ApplyOperator(factory, state, op);
    }
    return total;
}

vector<RankedPlan> PlanCosts::Rank(HtnTermFactory *factory, HtnPlanner &planner, shared_ptr<HtnRuleSet> initialState,
                                   const HtnPlanner::SolutionsType &solutions, const Weights &weights,
                                   const function<void()> &beforePlan) const
{
    vector<RankedPlan> plans;
    for(size_t i = 0; i < solutions.size(); ++i)
    {
        RankedPlan plan;
        plan.index = i;
        if(beforePlan) { beforePlan(); }
        plan.cost = Cost(factory, planner, initialState, solutions[i]->operators());
        plan.value = plan.cost.Value(weights);
        plans.push_back(plan);
    }
    stable_sort(plans.begin(), plans.end(), [](const RankedPlan &a, const RankedPlan &b)
    {
        if(a.cost.IsInfinite() != b.cost.IsInfinite()) { return b.cost.IsInfinite(); }
        if(a.cost.unpricedSteps != b.cost.unpricedSteps) { return a.cost.unpricedSteps < b.cost.unpricedSteps; }
        return a.value < b.value;
    });
    return plans;
}
