import { ComponentFixture, TestBed } from '@angular/core/testing';

import { StoryPointEstimateComponent } from './story-point-estimate.component';

describe('StoryPointEstimateComponent', () => {
  let component: StoryPointEstimateComponent;
  let fixture: ComponentFixture<StoryPointEstimateComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [StoryPointEstimateComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(StoryPointEstimateComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
