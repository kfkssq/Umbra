#include "UmbraSkillEditorLibrary.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "AnimGraphNode_Slot.h"
#include "AnimGraphNode_LayeredBoneBlend.h"
#include "EdGraph/EdGraph.h"

bool UUmbraSkillEditorLibrary::ConfigureSparrowCyclicMontage(UAnimMontage* Montage, UAnimSequence* Sequence, float CycleStart, int32 Shots)
{
    // Never rewrite the vendor sequence or a montage outside the explicit Rogue namespace.
    if (!Montage || !Sequence || !Montage->GetPathName().StartsWith(TEXT("/Game/Skills/Rogue/"))
        || Montage->GetSkeleton()!=Sequence->GetSkeleton() || Shots<1 || Shots>8
        || !FMath::IsFinite(CycleStart) || CycleStart<=0.f || CycleStart>=Sequence->GetPlayLength()) return false;
    Montage->Modify();
    Montage->SlotAnimTracks.SetNum(1);
    auto& Slot=Montage->SlotAnimTracks[0];
    Slot.SlotName=TEXT("UpperBody");
    Slot.AnimTrack.AnimSegments.Reset();
    float Cursor=0.f;
    const auto Add=[&](float Start,float End)
    {
        FAnimSegment Segment;
        Segment.SetAnimReference(Sequence,true);
        Segment.AnimStartTime=Start; Segment.AnimEndTime=End;
        Segment.StartPos=Cursor; Segment.AnimPlayRate=1.f; Segment.LoopingCount=1;
        Slot.AnimTrack.AnimSegments.Add(Segment);
        Cursor+=End-Start;
    };
    for (int32 I=0;I<Shots;++I)
    {
        Add(CycleStart,Sequence->GetPlayLength());
        Add(0.f,CycleStart);
    }
    Montage->BlendIn.SetBlendTime(.08f);
    Montage->BlendOut.SetBlendTime(.12f);
    Montage->SetCompositeLength(Montage->CalculateSequenceLength());
    Montage->PostEditChange(); Montage->MarkPackageDirty();
    return true;
}

FString UUmbraSkillEditorLibrary::DescribeSparrowCombatAnimation(UAnimBlueprint* Blueprint,UAnimMontage* Montage)
{
    FString Result;
    if (Blueprint)
    {
        TArray<UEdGraph*> Graphs; Blueprint->GetAllGraphs(Graphs);
        int32 Masks=0;
        for (const UEdGraph* Graph:Graphs)
            for (const UEdGraphNode* Node:Graph->Nodes)
            {
                if (Cast<UAnimGraphNode_LayeredBoneBlend>(Node)) ++Masks;
                Result+=FString::Printf(TEXT("Node %s %s\n"),*Graph->GetName(),*Node->GetClass()->GetName());
                if (const auto* Slot=Cast<UAnimGraphNode_Slot>(Node))
                    Result+=FString::Printf(TEXT("Slot %s\n"),*Slot->Node.SlotName.ToString());
            }
        Result+=FString::Printf(TEXT("LayeredBoneBlendCount=%d (zero means Slot name does not mask bones)\n"),Masks);
    }
    if (Montage)
    {
        Result+=FString::Printf(TEXT("Montage %s length=%.6f rate=%.6f blendIn=%.6f blendOut=%.6f\n"),
            *Montage->GetPathName(),Montage->GetPlayLength(),Montage->RateScale,
            Montage->GetDefaultBlendInTime(),Montage->GetDefaultBlendOutTime());
        for (const auto& Slot:Montage->SlotAnimTracks)
            for (const auto& S:Slot.AnimTrack.AnimSegments)
                Result+=FString::Printf(TEXT("Segment slot=%s source=%s start=%.6f sourceStart=%.6f sourceEnd=%.6f rate=%.6f loops=%d\n"),
                    *Slot.SlotName.ToString(),*GetPathNameSafe(S.GetAnimReference()),S.StartPos,S.AnimStartTime,S.AnimEndTime,S.AnimPlayRate,S.LoopingCount);
    }
    return Result;
}
