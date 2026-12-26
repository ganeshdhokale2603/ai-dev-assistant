import { ComponentFixture, TestBed } from '@angular/core/testing';

import { DependencyAnalysisComponent } from './dependency-analysis.component';

describe('DependencyAnalysisComponent', () => {
  let component: DependencyAnalysisComponent;
  let fixture: ComponentFixture<DependencyAnalysisComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DependencyAnalysisComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(DependencyAnalysisComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
