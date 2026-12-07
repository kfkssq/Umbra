#include "UI/UmbraSkillFramePresentation.h"

FString UmbraSkillFrame::CooldownText(float Remaining)
{
    if(Remaining<=0.f||!FMath::IsFinite(Remaining))return {};
    return Remaining<1.f?FString::Printf(TEXT("%.1f"),FMath::Max(.1f,FMath::CeilToFloat(Remaining*10.f-.0001f)/10.f))
        :FString::FromInt(FMath::CeilToInt(Remaining));
}
float UmbraSkillFrame::ToggleBrightness(double Seconds)
{
    return .18f+.82f*FMath::Square(.5f+.5f*float(FMath::Cos(Seconds*2.*PI/1.2)));
}
TArray<FVector2f> UmbraSkillFrame::RemainingPerimeter(float Remaining)
{
    TArray<FVector2f> Points;
    if(Remaining<=0.f)return Points;
    const float Start=1.f-FMath::Clamp(Remaining,0.f,1.f);
    const auto Point=[](float Fraction)
    {
        const float Angle=Fraction*2.f*PI;
        const FVector2f Ray(-FMath::Sin(Angle),-FMath::Cos(Angle));
        return FVector2f(.5f,.5f)+Ray*(.5f/FMath::Max(FMath::Abs(Ray.X),FMath::Abs(Ray.Y)));
    };
    Points.Add(Point(Start));
    for(const float Corner:{.125f,.375f,.625f,.875f})if(Corner>Start)Points.Add(Point(Corner));
    Points.Add(FVector2f(.5f,0.f));
    return Points;
}
