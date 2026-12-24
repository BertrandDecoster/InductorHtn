//
//  PlanCostsTests.cpp
//  TestLib
//
//  What a plan costs, the order of the plans, and the operators that have no cost
//
#include <cmath>
#include <limits>
#include "FXPlatform/Prolog/HtnRuleSet.h"
#include "FXPlatform/Prolog/HtnTerm.h"
#include "FXPlatform/Prolog/HtnTermFactory.h"
#include "FXPlatform/Htn/HtnCompiler.h"
#include "FXPlatform/Htn/HtnPlanner.h"
#include "FXPlatform/Htn/PlanCosts.h"
#include "Tests/ParserTestBase.h"
#include "UnitTest++/UnitTest++.h"
using namespace Prolog;

SUITE(PlanCostsTests)
{
    // One time for an operator, whoever its first argument is does it
    static PlanCosts::Function Takes(double time, double life = 0)
    {
        return [=](HtnTerm &op, HtnRuleSet &, OperatorCost &cost)
        {
            string who = op.arguments()[0]->name();
            cost.time = time;
            cost.busy.push_back(who);
            if(life != 0) { cost.spent["life"][who] = life; }
            return true;
        };
    }

    class Helper
    {
    public:
        Helper(const string &program) :
            factory(new HtnTermFactory()), state(new HtnRuleSet()), planner(new HtnPlanner()),
            compiler(new HtnCompiler(factory.get(), state.get(), planner.get()))
        {
            compiler->ClearWithNewRuleSet();
            CHECK(compiler->Compile(program));
            solutions = planner->FindAllPlans(factory.get(), compiler->compilerOwnedRuleSet(), compiler->goals());
        }

        vector<RankedPlan> Rank(const PlanCosts::Weights &weights = PlanCosts::Weights())
        {
            return costs.Rank(factory.get(), *planner, compiler->compilerOwnedRuleSet(), *solutions, weights);
        }

        // The first step of each plan, best first
        string Order(const PlanCosts::Weights &weights = PlanCosts::Weights())
        {
            string order;
            for(const RankedPlan &plan : Rank(weights)) { order += (*solutions)[plan.index]->operators()[0]->name() + " "; }
            return order;
        }

        shared_ptr<HtnTermFactory> factory;
        shared_ptr<HtnRuleSet> state;
        shared_ptr<HtnPlanner> planner;
        shared_ptr<HtnCompiler> compiler;
        shared_ptr<HtnPlanner::SolutionsType> solutions;
        PlanCosts costs;
    };

    // Four ways to win, in this order: opA; opB, opB; opC, opA; opD
    static const char *FourWays =
        "win(?x) :- if(who(?x)), do(opA(?x)). win(?x) :- if(who(?x)), do(opB(?x), opB(?x))."
        "win(?x) :- if(who(?x)), do(opC(?x), opA(?x)). win(?x) :- if(who(?x)), do(opD(?x))."
        "opA(?x) :- del(), add(). opB(?x) :- del(), add(). opC(?x) :- del(), add(). opD(?x) :- del(), add()."
        "who(ann). goals(win(ann)).";

    // A host whose functions follow the plan (who stands where) starts afresh with each one
    TEST(TheHostIsToldBeforeEachPlansFirstOperator)
    {
        Helper h(FourWays);
        int begun = 0, sinceBegun = 0;
        vector<int> firsts;
        for(const char *name : { "opA/1", "opB/1", "opC/1", "opD/1" })
        {
            h.costs.Set(name, [&](HtnTerm &, HtnRuleSet &, OperatorCost &cost)
            {
                if(sinceBegun++ == 0) { firsts.push_back(begun); }
                cost.time = 1;
                return true;
            });
        }
        h.costs.Rank(h.factory.get(), *h.planner, h.compiler->compilerOwnedRuleSet(), *h.solutions, PlanCosts::Weights(),
                     [&]() { ++begun; sinceBegun = 0; });
        CHECK_EQUAL(4, begun);
        CHECK_EQUAL(4u, firsts.size());
        for(size_t i = 0; i < firsts.size(); ++i) { CHECK_EQUAL((int)i + 1, firsts[i]); }
    }

    TEST(PlansAreOrderedByTheirCost)
    {
        Helper h(FourWays);
        CHECK_EQUAL(4u, h.solutions->size());
        h.costs.Set("opA/1", Takes(5)); h.costs.Set("opB/1", Takes(1)); h.costs.Set("opC/1", Takes(0)); h.costs.Set("opD/1", Takes(4));
        CHECK_EQUAL("opB opD opA opC ", h.Order());
    }

    TEST(TheWeightsChangeTheOrder)
    {
        Helper h(FourWays);
        h.costs.Set("opA/1", Takes(5)); h.costs.Set("opB/1", Takes(1, 0.5)); h.costs.Set("opC/1", Takes(9)); h.costs.Set("opD/1", Takes(6));
        CHECK_EQUAL("opB opA opD opC ", h.Order({{"life", 1}}));
        CHECK_EQUAL("opA opD opB opC ", h.Order({{"life", 10}}));
        CHECK_EQUAL("opB opA opD opC ", h.Order({{"life", 40}, {"time", 100}}));
        CHECK_CLOSE(2 * 3 + 1 * 20.0, h.Rank({{"time", 3}, {"life", 20}})[2].value, 1e-9);
    }

    TEST(AnOperatorWithoutACostRanksItsPlansLast_ByHowManySteps)
    {
        Helper h(FourWays);
        h.costs.Set("opA/1", Takes(50));
        // Known: opA. One unknown step: opC (55 known), opD (0 known). Two: opB
        CHECK_EQUAL("opA opD opC opB ", h.Order());
        CHECK_EQUAL(2, h.Rank()[3].cost.unpricedSteps);
    }

    TEST(WithNoCostAtAllThePlansWithFewestStepsComeFirst)
    {
        Helper h(FourWays);
        CHECK_EQUAL("opA opD opB opC ", h.Order());
    }

    TEST(AnInfiniteCostIsAfterEverything)
    {
        Helper h(FourWays);
        h.costs.Set("opA/1", Takes(std::numeric_limits<double>::infinity())); h.costs.Set("opB/1", Takes(1));
        CHECK_EQUAL("opB opD opA opC ", h.Order());
        CHECK_EQUAL("opB opD opA opC ", h.Order({{"time", 0}}));
    }

    TEST(AFunctionThatCanNotTellCountsAsMissing)
    {
        Helper h(FourWays);
        h.costs.Set("opA/1", Takes(std::numeric_limits<double>::quiet_NaN())); h.costs.Set("opB/1", Takes(7)); h.costs.Set("opD/1", Takes(-1));
        h.costs.Set("opC/1", [](HtnTerm &, HtnRuleSet &, OperatorCost &) { return false; });
        CHECK_EQUAL("opB opA opD opC ", h.Order());
        CHECK_EQUAL("", h.costs.CheckRuleset(*h.planner, "test"));
    }

    TEST(TheMissingOnesAreNamedWithTheirArguments)
    {
        Helper h("win(?x) :- if(), do(opWalk(?x, home), opHit(?x)). opWalk(?x, ?to) :- del(), add(). opHit(?x) :- del(), add()."
                 "opSecret(?x) :- hidden, del(), add(). goals(win(ann)).");
        h.costs.Set("opWalk/3", Takes(1));      // Not the same operator
        h.costs.Set("opHit/1", Takes(1));
        CHECK_EQUAL("HTN costs: level has 1 operator(s) without a cost function: opWalk/2. The plans that use them rank after the others.\n",
                    h.costs.CheckRuleset(*h.planner, "level"));
        h.costs.Set("opWalk/2", Takes(1));
        CHECK_EQUAL("", h.costs.CheckRuleset(*h.planner, "level"));
    }

    TEST(TwoWhoWorkApartCostTheLongestOfTheTwo)
    {
        Helper h("win :- if(), do(opWalk(ann), opWalk(ann), opWalk(bob), opMeet(ann, bob)). opWalk(?x) :- del(), add()."
                 "opMeet(?x, ?y) :- del(), add(). goals(win).");
        h.costs.Set("opWalk/1", Takes(3));
        h.costs.Set("opMeet/2", [](HtnTerm &op, HtnRuleSet &, OperatorCost &cost)
        {
            cost.time = 1; cost.busy = { op.arguments()[0]->name(), op.arguments()[1]->name() };
            return true;
        });
        PlanCost cost = h.Rank()[0].cost;
        CHECK_EQUAL(7, cost.time);
        CHECK_EQUAL(10, cost.work);
    }

    TEST(ACostSeesTheFactsBeforeItsStep_AndTheCallersFactsStay)
    {
        Helper h("win :- if(), do(opWalk(ann), opOpen(door), opWalk(ann)). opWalk(?x) :- del(), add()."
                 "opOpen(?d) :- del(closed(?d)), add(open(?d)). closed(door). goals(win).");
        HtnTermFactory *factory = h.factory.get();
        h.costs.Set("opOpen/1", Takes(0));
        h.costs.Set("opWalk/1", [factory](HtnTerm &op, HtnRuleSet &state, OperatorCost &cost)
        {
            bool closed = state.HasFact(factory->CreateFunctor("closed", { factory->CreateConstant("door") }));
            cost.time = closed ? 12 : 2;
            cost.busy.push_back(op.arguments()[0]->name());
            return true;
        });
        CHECK_EQUAL(14, h.Rank()[0].cost.time);
        CHECK_EQUAL(14, h.Rank()[0].cost.time);
        CHECK_EQUAL("closed(door) => ", h.compiler->compilerOwnedRuleSet()->ToStringFacts().substr(0, 16));
    }

    TEST(AMethodMarkerCostsNothingAndNeedsNoFunction)
    {
        Helper h("win(?x) :- if(who(?x)), do(m2_win(?x), opB(?x), opB(?x)). win(?x) :- if(who(?x)), do(m1_win(?x), opA(?x))."
                 "m2_win(?x) :- del(), add(). m1_win(?x) :- del(), add(). opA(?x) :- del(), add(). opB(?x) :- del(), add()."
                 "m_odd(?x) :- del(), add(). who(ann). goals(win(ann)).");
        CHECK_EQUAL("m1_win m2_win ", h.Order());       // One step without a cost, then two: no marker counted
        CHECK_EQUAL(2, h.Rank()[1].cost.unpricedSteps);
        h.costs.Set("opA/1", Takes(5)); h.costs.Set("opB/1", Takes(1));
        CHECK_EQUAL("m2_win m1_win ", h.Order());
        CHECK_EQUAL(1u, h.costs.Missing(*h.planner).size());
        CHECK_EQUAL("m_odd/1", h.costs.Missing(*h.planner)[0]);
    }

    TEST(AHiddenOperatorDoesNotBreakTheReplay)
    {
        Helper h("win :- if(), do(opHide(door), opUse(door)). opHide(?d) :- hidden, del(), add(ready(?d))."
                 "opUse(?d) :- del(ready(?d)), add(used(?d)). goals(win).");
        CHECK_EQUAL(1u, h.solutions->size());
        h.costs.Set("opUse/1", Takes(1));
        CHECK_EQUAL(1, h.Rank()[0].cost.time);
    }
}
