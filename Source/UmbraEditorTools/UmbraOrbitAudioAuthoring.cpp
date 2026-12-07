#include "UmbraSkillEditorLibrary.h"
#include "Sound/SoundCue.h"
#include "Sound/SoundNodeMixer.h"
#include "Sound/SoundNodeWavePlayer.h"
#include "Sound/SoundWave.h"
#include "EdGraph/EdGraphNode.h"

bool UUmbraSkillEditorLibrary::ConfigureOrbitImpactLayers(USoundCue* Cue, USoundWave* Blade, USoundWave* Fire)
{
    if (!Cue || !Blade || !Fire || !Cue->GetPathName().StartsWith(TEXT("/Game/Skills/Greystone/Audio/SC_OrbitSword_Impact"))) return false;
    if (Cue->FirstNode)
    {
        // Readback validates saved assets without rebuilding or accumulating graph nodes.
        auto* Mixer = Cast<USoundNodeMixer>(Cue->FirstNode);
        if (!Mixer || Mixer->ChildNodes.Num()!=2 || Mixer->InputVolume!=TArray<float>({1.f,1.f})) return false;
        auto* A = Cast<USoundNodeWavePlayer>(Mixer->ChildNodes[0]);
        auto* B = Cast<USoundNodeWavePlayer>(Mixer->ChildNodes[1]);
        return A && B && A->GetSoundWave()==Blade && B->GetSoundWave()==Fire && !A->bLooping && !B->bLooping && Cue->VolumeMultiplier==1.f;
    }
    Cue->Modify();
    auto* Mixer = Cue->ConstructSoundNode<USoundNodeMixer>();
    TArray<USoundNode*> Children;
    for (auto* Wave : {Blade,Fire})
    {
        auto* Player = Cue->ConstructSoundNode<USoundNodeWavePlayer>();
        Player->SetSoundWave(Wave); Player->bLooping=false; Children.Add(Player);
    }
    Mixer->SetChildNodes(Children); Mixer->InputVolume={1.f,1.f};
    Mixer->GraphNode->ReconstructNode();
    Cue->FirstNode=Mixer; Cue->VolumeMultiplier=1.f;
    Cue->LinkGraphNodesFromSoundNodes(); Cue->PostEditChange(); Cue->MarkPackageDirty();
    return true;
}
